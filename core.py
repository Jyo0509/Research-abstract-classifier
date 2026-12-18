"""Core (non-UI) logic for the Research Abstract Topic Classifier.

Everything that can be tested without Streamlit or the network lives here:
CSV validation, taxonomy parsing, Groq calls, output validation, citation
validation, and pandas-based tables. All counts/filters use pandas, never the LLM.
"""
from __future__ import annotations

import json
import re
import time
from pathlib import Path

import pandas as pd

REQUIRED_COLUMNS = ["paper_id", "title", "year", "venue", "abstract", "keywords"]
UNCLASSIFIED = "Unclassified"
MAX_ABSTRACT_CHARS = 3000        # very long abstracts are cut before being sent
MAX_PAPERS_IN_SURVEY = 20        # keep survey prompts small
PROMPT_DIR = Path(__file__).parent / "prompts"


class LLMError(Exception):
    """Problem talking to the Groq API (key, network, rate limit...)."""


class AIOutputError(Exception):
    """The model answered, but the answer is unusable (bad JSON, bad tags...)."""


class SurveyRejected(Exception):
    """The survey paragraph broke the citation rule after all retries."""

    def __init__(self, problems):
        super().__init__("; ".join(problems))
        self.problems = problems


# ----------------------------------------------------------------------------
# CSV handling
# ----------------------------------------------------------------------------
def read_csv(source) -> pd.DataFrame:
    """Read a CSV (path or uploaded file) and turn failures into clear errors."""
    try:
        return pd.read_csv(source)
    except UnicodeDecodeError:
        if hasattr(source, "seek"):
            source.seek(0)
        return pd.read_csv(source, encoding="latin-1")
    except pd.errors.EmptyDataError:
        raise ValueError("The uploaded file is empty.")
    except pd.errors.ParserError as exc:
        raise ValueError(f"Could not read the file as a CSV: {exc}")


def validate_dataframe(df: pd.DataFrame):
    """Check required columns and clean types. Returns (clean_df, warnings)."""
    warnings = []
    if df is None or df.empty:
        raise ValueError("The file has no data rows.")

    df = df.copy()
    df.columns = [str(c).strip().lower() for c in df.columns]
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(
            f"Missing required column(s): {', '.join(missing)}. "
            f"The CSV must contain: {', '.join(REQUIRED_COLUMNS)}."
        )

    df = df[REQUIRED_COLUMNS].copy()
    df["paper_id"] = df["paper_id"].fillna("").astype(str).str.strip()
    for col in ("title", "venue", "abstract", "keywords"):
        df[col] = df[col].fillna("").astype(str).str.strip()

    blank = df["abstract"].eq("")
    if blank.any():
        warnings.append(f"{int(blank.sum())} row(s) with an empty abstract were removed.")
        df = df[~blank]
    if df.empty:
        raise ValueError("No rows contain abstract text.")

    if df["paper_id"].eq("").any():
        raise ValueError("Every row needs a paper_id.")
    dups = df.loc[df["paper_id"].duplicated(), "paper_id"].unique().tolist()
    if dups:
        raise ValueError(f"paper_id must be unique. Duplicates found: {', '.join(dups[:5])}")

    years = pd.to_numeric(df["year"], errors="coerce")
    if years.isna().any():
        raise ValueError("The 'year' column must contain only numbers (e.g. 2023).")
    df["year"] = years.astype(int)

    return df.reset_index(drop=True), warnings


def parse_taxonomy(text: str):
    """One tag per line -> clean unique list."""
    tags, seen = [], set()
    for line in text.splitlines():
        tag = line.strip().strip("-•* ").strip()
        if tag and tag.lower() not in seen:
            seen.add(tag.lower())
            tags.append(tag)
    if len(tags) < 2:
        raise ValueError("Please enter at least 2 topic tags (one per line).")
    if len(tags) > 30:
        raise ValueError("Please use at most 30 tags.")
    return tags


# ----------------------------------------------------------------------------
# Prompts
# ----------------------------------------------------------------------------
def load_prompt(name_or_path) -> str:
    path = Path(name_or_path)
    if not path.is_absolute() and not path.exists():
        path = PROMPT_DIR / name_or_path
    return path.read_text(encoding="utf-8")


def split_prompt(template: str):
    """Prompt files hold '### SYSTEM' and '### USER' sections."""
    head, _, user = template.partition("### USER")
    return head.replace("### SYSTEM", "").strip(), user.strip()


def render(template: str, **values) -> str:
    out = template
    for key, val in values.items():
        out = out.replace("{{" + key + "}}", str(val))
    return out


# ----------------------------------------------------------------------------
# Groq call + parsing
# ----------------------------------------------------------------------------
_NOT_CHAT = ("whisper", "tts", "guard", "orpheus", "compound", "embed", "safeguard", "transcri")
_PREFERRED = ("llama-3.1-8b-instant", "gpt-oss-20b", "gpt-oss-120b", "llama-3.3", "llama-4", "qwen")


def list_chat_models(client):
    """Ask Groq which models this account can use right now (names change often)."""
    ids = [m.id for m in client.models.list().data]
    return sorted(i for i in ids if not any(x in i.lower() for x in _NOT_CHAT))


def pick_default_model(ids, wanted=None):
    """Pick a sensible default from the live list; honour GROQ_MODEL if it exists."""
    if wanted and wanted in ids:
        return wanted
    for pref in _PREFERRED:
        for i in ids:
            if pref in i.lower():
                return i
    return ids[0] if ids else None


def chat(client, model, system, user, json_mode=True, max_tokens=1500,
         temperature=0.1, retries=3) -> str:
    kwargs = dict(
        model=model,
        messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
        temperature=temperature,
        max_tokens=max_tokens,
    )
    if json_mode:
        kwargs["response_format"] = {"type": "json_object"}

    for attempt in range(retries):
        try:
            resp = client.chat.completions.create(**kwargs)
            content = resp.choices[0].message.content or ""
            content = re.sub(r"<think>.*?</think>", "", content, flags=re.DOTALL)  # reasoning models
            if not content.strip():
                raise AIOutputError("The model returned an empty response.")
            return content
        except AIOutputError:
            raise
        except Exception as exc:  # classify by name so tests don't need the SDK
            name = type(exc).__name__
            if name == "RateLimitError":
                if attempt == retries - 1:
                    raise LLMError(
                        "Groq rate limit reached. Wait a minute and try again, "
                        "or process fewer papers at a time."
                    )
                time.sleep(2 ** (attempt + 1))
            elif name == "BadRequestError" and json_mode and "response_format" in kwargs:
                kwargs.pop("response_format")      # this model has no JSON mode: ask without it
                json_mode = False
            elif getattr(exc, "status_code", None) == 404:
                raise LLMError(f"The model '{model}' is not available for your account. "
                               "Choose another model in the sidebar.")
            elif name == "AuthenticationError":
                raise LLMError("Groq rejected the API key. Check GROQ_API_KEY.")
            elif name in ("APIConnectionError", "APITimeoutError"):
                raise LLMError("Could not reach the Groq API. Check your internet connection.")
            elif hasattr(exc, "status_code"):
                raise LLMError(f"Groq API error ({exc.status_code}): {getattr(exc, 'message', exc)}")
            else:
                raise LLMError(f"Unexpected error while calling Groq: {exc}")
    raise LLMError("The Groq API did not return a result.")


def parse_json_object(text: str) -> dict:
    cleaned = re.sub(r"^```(?:json)?|```$", "", text.strip(), flags=re.MULTILINE).strip()
    try:
        data = json.loads(cleaned)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", cleaned, flags=re.DOTALL)
        if not match:
            raise AIOutputError("The model did not return valid JSON.")
        try:
            data = json.loads(match.group(0))
        except json.JSONDecodeError:
            raise AIOutputError("The model did not return valid JSON.")
    if not isinstance(data, dict):
        raise AIOutputError("The model returned JSON, but not an object.")
    return data


# ----------------------------------------------------------------------------
# Tagging + summarising
# ----------------------------------------------------------------------------
def validate_tag_output(data: dict, taxonomy):
    """Make sure tags come from the taxonomy and the summary has sensible length."""
    # Match model output to the allowed taxonomy without allowing new topics.
    # Normalisation handles harmless differences such as punctuation, hyphens,
    # extra spaces, and capitalisation (e.g. "signal-processing").
    def normalise(value):
        return re.sub(r"[^a-z0-9]+", "", str(value).lower())

    lookup = {normalise(tag): tag for tag in taxonomy}
    raw_tags = data.get("tags")
    if not isinstance(raw_tags, list):
        raise AIOutputError("'tags' is missing or is not a list.")

    clean = []
    for tag in raw_tags:
        canon = lookup.get(normalise(tag))
        if canon and canon not in clean:
            clean.append(canon)
    clean = clean[:3]

    # If the model invents a topic, do not fail the whole paper. Keep any
    # valid taxonomy matches; if none match, mark it Unclassified.
    if not clean:
        clean = [UNCLASSIFIED]

    summary = data.get("summary")
    if not isinstance(summary, str) or not summary.strip():
        raise AIOutputError("'summary' is missing.")
    n_words = len(summary.split())
    if n_words < 15 or n_words > 55:
        raise AIOutputError(f"Summary length was {n_words} words (target is about 40).")
    return {"tags": clean, "summary": summary.strip()}


def tag_paper(client, model, row, taxonomy, template):
    """Return {'tags': [...], 'summary': '...', 'truncated': bool} for one paper."""
    abstract = str(row["abstract"])
    truncated = len(abstract) > MAX_ABSTRACT_CHARS
    if truncated:
        abstract = abstract[:MAX_ABSTRACT_CHARS] + " ..."

    system, user_tpl = split_prompt(template)
    user = render(
        user_tpl,
        taxonomy="\n".join(f"- {t}" for t in taxonomy),
        title=row["title"],
        keywords=row["keywords"] or "(none)",
        abstract=abstract,
    )

    last_error = None
    for attempt in range(2):
        prompt = user if attempt == 0 else (
            user + f"\n\nYour previous answer was unusable ({last_error}). "
                   "Follow the rules exactly and return only the JSON object."
        )
        try:
            raw = chat(client, model, system, prompt, json_mode=True)
            result = validate_tag_output(parse_json_object(raw), taxonomy)
            result["truncated"] = truncated
            return result
        except AIOutputError as exc:
            last_error = exc
    raise AIOutputError(str(last_error))


def build_tagged_df(df: pd.DataFrame, results: dict) -> pd.DataFrame:
    tagged = df[df["paper_id"].isin(results)].copy()
    tagged["tags"] = tagged["paper_id"].map(lambda p: results[p]["tags"])
    tagged["summary"] = tagged["paper_id"].map(lambda p: results[p]["summary"])
    return tagged


def papers_for_tag(tagged: pd.DataFrame, tag: str) -> pd.DataFrame:
    return tagged[tagged["tags"].apply(lambda tags: tag in tags)]


def trend_table(tagged: pd.DataFrame) -> pd.DataFrame:
    """Papers per year per tag (pandas, not the LLM)."""
    exploded = tagged[["year", "tags"]].explode("tags")
    return exploded.groupby(["year", "tags"]).size().unstack(fill_value=0).sort_index()


# ----------------------------------------------------------------------------
# Survey paragraph + citation validation (the CRITICAL AI RULE)
# ----------------------------------------------------------------------------
_CITE_RE = re.compile(r"\[([^\[\]]+)\]")
_FORBIDDEN = [
    (re.compile(r"\bet al\b", re.I), "mentions authors ('et al.')"),
    (re.compile(r"\b10\.\d{4,9}/\S+"), "contains a DOI"),
    (re.compile(r"https?://|www\.", re.I), "contains a URL"),
    (re.compile(r"\([A-Z][A-Za-z\-]+(?:,| and| &)[^)]*\b(?:19|20)\d{2}\)"), "uses an author-year citation"),
    (re.compile(r"\b(?:Dr|Prof|Professor)\.? [A-Z]"), "mentions a person by name"),
]


def extract_citations(text: str):
    ids = []
    for match in _CITE_RE.finditer(text):
        for part in re.split(r"[;,]", match.group(1)):
            part = part.strip()
            if part:
                ids.append(part)
    return ids


def validate_survey(text: str, allowed_ids, min_distinct: int = 1):
    """Return (problems, cited_ids). Empty problems list means the paragraph is valid."""
    problems = []
    cited = extract_citations(text)
    if not cited:
        problems.append("it contains no [paper_id] citations")
    unknown = sorted({c for c in cited if c not in allowed_ids})
    if unknown:
        problems.append("it cites IDs that are not in the data: " + ", ".join(unknown))
    valid_distinct = len({c for c in cited if c in allowed_ids})
    if cited and valid_distinct < min_distinct and not unknown:
        problems.append(f"it cites only {valid_distinct} paper(s); at least {min_distinct} are required")
    for pattern, label in _FORBIDDEN:
        if pattern.search(text):
            problems.append(label)
    return problems, cited


def generate_survey(client, model, tag, papers: pd.DataFrame, template):
    """Return (paragraph, cited_ids) or raise SurveyRejected / LLMError."""
    papers = papers.sort_values("year", ascending=False).head(MAX_PAPERS_IN_SURVEY)
    if papers.empty:
        raise ValueError("No papers carry this tag.")

    payload = [
        {"paper_id": r.paper_id, "title": r.title, "year": int(r.year), "summary": r.summary}
        for r in papers.itertuples()
    ]
    allowed = set(papers["paper_id"])
    min_cites = min(3, len(payload))
    system_tpl, user_tpl = split_prompt(template)
    system = render(system_tpl, example_id=payload[0]["paper_id"])

    feedback, problems = "", []
    for _ in range(3):
        user = render(
            user_tpl,
            tag=tag,
            papers=json.dumps(payload, ensure_ascii=False, indent=1),
            example_id=payload[0]["paper_id"],
            min_cites=min_cites,
            feedback=feedback,
        )
        text = chat(client, model, system, user, json_mode=False,
                    max_tokens=1500, temperature=0.2).strip()
        problems, cited = validate_survey(text, allowed, min_distinct=min_cites)
        if not problems:
            return text, sorted(set(cited))
        feedback = ("Your previous attempt was rejected because: " + "; ".join(problems)
                    + ". Rewrite the paragraph and fix these problems.")
    raise SurveyRejected(problems)
