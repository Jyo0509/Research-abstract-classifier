"""Offline tests (no API key needed). Run with:  python -m pytest -q"""
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import core  # noqa: E402

TAX = ["Machine Learning", "Computer Vision", "Cybersecurity"]


class FakeClient:
    """Mimics groq.Groq().chat.completions.create using canned replies."""
    def __init__(self, replies):
        self.replies = list(replies)
        self.calls = 0
        self.chat = SimpleNamespace(completions=SimpleNamespace(create=self._create))

    def _create(self, **kwargs):
        text = self.replies[min(self.calls, len(self.replies) - 1)]
        self.calls += 1
        return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=text))])


def good_df():
    return pd.DataFrame({"paper_id": ["A1", "A2"], "title": ["t1", "t2"], "year": [2020, 2021],
                         "venue": ["V", "V"], "abstract": ["abs one", "abs two"], "keywords": ["k", None]})


# ---- CSV validation --------------------------------------------------------
def test_valid_csv_passes():
    df, warns = core.validate_dataframe(good_df())
    assert len(df) == 2 and df["year"].dtype.kind == "i" and warns == []


def test_missing_column_gives_clear_error():
    with pytest.raises(ValueError, match="Missing required column"):
        core.validate_dataframe(good_df().drop(columns=["venue"]))


def test_empty_dataframe_rejected():
    with pytest.raises(ValueError):
        core.validate_dataframe(pd.DataFrame())


def test_duplicate_ids_rejected():
    df = good_df(); df["paper_id"] = ["A1", "A1"]
    with pytest.raises(ValueError, match="unique"):
        core.validate_dataframe(df)


def test_blank_abstract_removed_with_warning():
    df = good_df(); df.loc[1, "abstract"] = ""
    clean, warns = core.validate_dataframe(df)
    assert len(clean) == 1 and warns


def test_sample_csv_is_valid_and_big_enough():
    df, _ = core.validate_dataframe(core.read_csv(Path(__file__).resolve().parent.parent / "data" / "paper_abstracts.csv"))
    assert len(df) >= 60


# ---- Taxonomy --------------------------------------------------------------
def test_taxonomy_parsing():
    assert core.parse_taxonomy("A\n\n - B \nA\n") == ["A", "B"]
    with pytest.raises(ValueError):
        core.parse_taxonomy("only one")


# ---- Tag output validation -------------------------------------------------
SUMMARY = " ".join(["word"] * 40)


def test_tags_are_forced_into_taxonomy_and_capped():
    out = core.validate_tag_output({"tags": ["machine learning", "Computer Vision", "Cybersecurity", "Junk"], "summary": SUMMARY}, TAX)
    assert out["tags"] == ["Machine Learning", "Computer Vision", "Cybersecurity"]


def test_empty_tags_means_unclassified():
    out = core.validate_tag_output({"tags": [], "summary": SUMMARY}, TAX)
    assert out["tags"] == [core.UNCLASSIFIED]


def test_invented_tags_rejected():
    with pytest.raises(core.AIOutputError):
        core.validate_tag_output({"tags": ["Quantum Gardening"], "summary": SUMMARY}, TAX)


def test_bad_summary_length_rejected():
    with pytest.raises(core.AIOutputError):
        core.validate_tag_output({"tags": ["Machine Learning"], "summary": "too short"}, TAX)


def test_json_parsing_handles_code_fences():
    assert core.parse_json_object('```json\n{"a": 1}\n```') == {"a": 1}
    with pytest.raises(core.AIOutputError):
        core.parse_json_object("not json at all")


def test_tag_paper_retries_after_bad_output_and_truncates_long_abstract():
    good = json.dumps({"tags": ["Machine Learning"], "summary": SUMMARY})
    client = FakeClient(["garbage", good])
    row = {"title": "T", "keywords": "", "abstract": "x" * 5000}
    tpl = core.load_prompt("tag_and_summarize.txt")
    res = core.tag_paper(client, "m", row, TAX, tpl)
    assert client.calls == 2 and res["truncated"] is True and res["tags"] == ["Machine Learning"]


# ---- Citation rule (critical) ---------------------------------------------
ALLOWED = {"P001", "P002", "P003"}


def test_valid_paragraph_passes():
    problems, cited = core.validate_survey("Work A [P001] and B [P002, P003] agree.", ALLOWED, 3)
    assert problems == [] and set(cited) == ALLOWED


def test_unknown_id_rejected():
    problems, _ = core.validate_survey("Claim [P001] and another [P999].", ALLOWED)
    assert any("P999" in p for p in problems)


def test_no_citation_rejected():
    problems, _ = core.validate_survey("A paragraph without citations.", ALLOWED)
    assert problems


@pytest.mark.parametrize("bad", [
    "Smith et al. showed this [P001].",
    "See doi 10.1109/ACCESS.2020.123456 [P001].",
    "Described in (Kumar and Rao, 2021) [P001].",
    "Visit https://example.com [P001].",
])
def test_fabricated_references_rejected(bad):
    problems, _ = core.validate_survey(bad, ALLOWED)
    assert problems


def test_generate_survey_retries_then_accepts():
    papers = pd.DataFrame({"paper_id": ["P001", "P002", "P003"], "title": list("abc"),
                           "year": [2021, 2022, 2023], "summary": ["s1", "s2", "s3"]})
    bad = "Invented claim [P777]."
    good = "Methods improve [P001], extend [P002] and generalise [P003]."
    client = FakeClient([bad, good])
    text, cited = core.generate_survey(client, "m", "ML", papers, core.load_prompt("survey.txt"))
    assert client.calls == 2 and cited == ["P001", "P002", "P003"]


def test_generate_survey_rejects_after_three_bad_tries():
    papers = pd.DataFrame({"paper_id": ["P001"], "title": ["a"], "year": [2021], "summary": ["s"]})
    client = FakeClient(["Made up [P555]."])
    with pytest.raises(core.SurveyRejected):
        core.generate_survey(client, "m", "ML", papers, core.load_prompt("survey.txt"))


# ---- pandas helpers --------------------------------------------------------
def test_trend_table_counts_with_pandas():
    df, _ = core.validate_dataframe(good_df())
    results = {"A1": {"tags": ["Machine Learning"], "summary": "s"},
               "A2": {"tags": ["Machine Learning", "Cybersecurity"], "summary": "s"}}
    trend = core.trend_table(core.build_tagged_df(df, results))
    assert trend.loc[2021, "Cybersecurity"] == 1 and trend["Machine Learning"].sum() == 2
