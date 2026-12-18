"""Research Abstract Topic Classifier - Streamlit UI.

Run with:  streamlit run app.py
"""
import os
from pathlib import Path

import pandas as pd
import streamlit as st
from dotenv import load_dotenv

import core

load_dotenv()

st.set_page_config(page_title="Research Abstract Topic Classifier", page_icon="📚", layout="wide")

SAMPLE_PATH = Path(__file__).parent / "data" / "paper_abstracts.csv"
DEFAULT_TAXONOMY = """Machine Learning
Natural Language Processing
Computer Vision
Wireless Communication
Internet of Things
Signal Processing
Embedded Systems
Cybersecurity
Healthcare AI"""


# ----------------------------------------------------------------------------
# Helpers
# ----------------------------------------------------------------------------
def get_api_key():
    """Key comes from st.secrets (cloud) or .env / environment (local). Never hardcoded."""
    try:
        key = st.secrets.get("GROQ_API_KEY")
    except Exception:  # no secrets.toml present
        key = None
    return key or os.getenv("GROQ_API_KEY")


@st.cache_resource
def get_client(api_key: str):
    from groq import Groq
    return Groq(api_key=api_key)


@st.cache_data(ttl=600, show_spinner=False)
def fetch_models(api_key: str):
    try:
        return core.list_chat_models(get_client(api_key))
    except Exception:
        return []


def load_into_state(source, label):
    st.session_state.load_error = None
    try:
        df, warns = core.validate_dataframe(core.read_csv(source))
    except ValueError as exc:
        st.session_state.load_error = str(exc)
        return
    st.session_state.df = df
    st.session_state.warnings = warns
    st.session_state.results = {}
    st.session_state.survey = None
    st.session_state.source = label


for key, default in {"df": None, "warnings": [], "results": {}, "survey": None,
                     "load_error": None, "source": None, "loaded_key": None,
                     "tax_key": None}.items():
    st.session_state.setdefault(key, default)

# ----------------------------------------------------------------------------
# Sidebar: taxonomy + model
# ----------------------------------------------------------------------------
with st.sidebar:
    st.header("⚙️ Settings")
    tax_text = st.text_area("Topic taxonomy (one tag per line)", DEFAULT_TAXONOMY, height=250)
    try:
        taxonomy = core.parse_taxonomy(tax_text)
    except ValueError as exc:
        st.error(str(exc))
        taxonomy = []
    api_key = get_api_key()
    model = None
    if api_key:
        st.success("GROQ_API_KEY found")
        models = fetch_models(api_key)
        if models:
            default = core.pick_default_model(models, os.getenv("GROQ_MODEL"))
            model = st.selectbox("Groq model (live list from your account)", models,
                                 index=models.index(default))
        else:
            st.warning("Could not fetch the model list. Type a model name from console.groq.com/docs/models.")
            model = st.text_input("Groq model", os.getenv("GROQ_MODEL", "llama-3.1-8b-instant"))
    else:
        st.error("GROQ_API_KEY not found. Add it to .env (local) or app Secrets (cloud).")

if st.session_state.tax_key != tuple(taxonomy):
    if st.session_state.results:
        st.session_state.results = {}
        st.session_state.survey = None
        st.sidebar.info("Taxonomy changed, so earlier tags were cleared. Tag the papers again.")
    st.session_state.tax_key = tuple(taxonomy)

st.title("📚 Research Abstract Topic Classifier")
st.caption("Upload abstracts → tag by topic → plain-language summaries → literature-survey paragraph.")

tab_upload, tab_tag, tab_browse, tab_survey = st.tabs(
    ["1 · Upload & Overview", "2 · Tag & Summarise", "3 · Browse & Trends", "4 · Survey Paragraph"]
)

# ----------------------------------------------------------------------------
# Tab 1: upload + overview (pandas only)
# ----------------------------------------------------------------------------
with tab_upload:
    uploaded = st.file_uploader("Upload paper_abstracts.csv", type=["csv"])
    if uploaded is not None:
        ukey = (uploaded.name, uploaded.size)
        if st.session_state.loaded_key != ukey:
            st.session_state.loaded_key = ukey
            load_into_state(uploaded, uploaded.name)
    if st.button("Or use the sample CSV"):
        st.session_state.loaded_key = None
        load_into_state(SAMPLE_PATH, "data/paper_abstracts.csv")

    if st.session_state.load_error:
        st.error(f"❌ {st.session_state.load_error}")

    df = st.session_state.df
    if df is None:
        st.info("Upload a CSV with columns: " + ", ".join(core.REQUIRED_COLUMNS))
    else:
        for w in st.session_state.warnings:
            st.warning(w)
        st.success(f"Loaded **{st.session_state.source}**")
        c1, c2, c3 = st.columns(3)
        c1.metric("Papers", len(df))
        c2.metric("Years", f"{df['year'].min()} – {df['year'].max()}")
        c3.metric("Venues", df["venue"].nunique())
        st.subheader("Preview")
        st.dataframe(df)
        left, right = st.columns(2)
        with left:
            st.subheader("Papers per year")
            st.bar_chart(df.groupby("year").size().rename("papers"))
        with right:
            st.subheader("Papers per venue")
            st.dataframe(df["venue"].value_counts().rename_axis("venue").reset_index(name="papers"))

# ----------------------------------------------------------------------------
# Tab 2: tag + summarise
# ----------------------------------------------------------------------------
with tab_tag:
    df = st.session_state.df
    if df is None:
        st.info("Load a CSV in tab 1 first.")
    elif not taxonomy:
        st.warning("Fix the taxonomy in the sidebar first.")
    elif not api_key:
        st.error("No GROQ_API_KEY found. See the README for setup.")
    else:
        results = st.session_state.results
        st.write(f"Tagged **{len(results)}** of **{len(df)}** papers.")
        batch = st.number_input("How many untagged papers to process now?", min_value=1,
                                max_value=len(df), value=min(10, len(df)),
                                help="Keep this small to stay within Groq's free rate limits.")
        if st.button("🏷️ Tag & summarise", type="primary"):
            template = core.load_prompt("tag_and_summarize.txt")
            client = get_client(api_key)
            todo = df[~df["paper_id"].isin(results)].head(int(batch))
            if todo.empty:
                st.info("All papers are already tagged.")
            else:
                bar = st.progress(0.0, text="Starting…")
                failed, stopped = [], False
                for i, (_, row) in enumerate(todo.iterrows(), start=1):
                    try:
                        results[row["paper_id"]] = core.tag_paper(client, model, row, taxonomy, template)
                    except core.AIOutputError as exc:
                        failed.append((row["paper_id"], str(exc)))
                    except core.LLMError as exc:
                        st.error(f"Stopped: {exc}")
                        stopped = True
                        break
                    bar.progress(i / len(todo), text=f"Processed {i}/{len(todo)}")
                if failed:
                    st.warning(f"{len(failed)} paper(s) could not be tagged (invalid AI output):")
                    st.dataframe(pd.DataFrame(failed, columns=["paper_id", "problem"]))
                if not failed and not stopped:
                    st.success(f"Done. {len(results)} of {len(df)} papers are tagged. Open tab 3 to browse them.")
        if results:
            n_trunc = sum(1 for r in results.values() if r.get("truncated"))
            if n_trunc:
                st.caption(f"ℹ️ {n_trunc} very long abstract(s) were shortened before being sent to the model.")
            n_un = sum(1 for r in results.values() if r["tags"] == [core.UNCLASSIFIED])
            if n_un:
                st.caption(f"ℹ️ {n_un} paper(s) did not fit any tag and are marked '{core.UNCLASSIFIED}'.")

# ----------------------------------------------------------------------------
# Tab 3: browse + trends (pandas only)
# ----------------------------------------------------------------------------
with tab_browse:
    df = st.session_state.df
    results = st.session_state.results
    if df is None or not results:
        st.info("Tag some papers in tab 2 first.")
    else:
        tagged = core.build_tagged_df(df, results)
        all_tags = sorted({t for tags in tagged["tags"] for t in tags})

        f1, f2, f3 = st.columns(3)
        pick_tags = f1.multiselect("Topic tag", all_tags)
        pick_venues = f2.multiselect("Venue", sorted(tagged["venue"].unique()))
        ymin, ymax = int(tagged["year"].min()), int(tagged["year"].max())
        years = f3.slider("Year", ymin, ymax, (ymin, ymax)) if ymin < ymax else (ymin, ymax)
        search = st.text_input("Search title or summary")

        view = tagged[tagged["year"].between(*years)]
        if pick_tags:
            view = view[view["tags"].apply(lambda ts: any(t in ts for t in pick_tags))]
        if pick_venues:
            view = view[view["venue"].isin(pick_venues)]
        if search:
            mask = (view["title"].str.contains(search, case=False, na=False)
                    | view["summary"].str.contains(search, case=False, na=False))
            view = view[mask]

        st.write(f"Showing **{len(view)}** of {len(tagged)} tagged papers")
        shown = view[["paper_id", "title", "year", "venue", "tags", "summary"]].copy()
        shown["tags"] = shown["tags"].apply(lambda ts: ", ".join(ts))
        if shown.empty:
            st.warning("No papers match these filters.")
        else:
            st.dataframe(shown)
            st.download_button("⬇️ Download tagged table (CSV)", shown.to_csv(index=False).encode("utf-8"),
                               file_name="tagged_papers.csv", mime="text/csv")

        st.subheader("Topic trend (papers per year)")
        trend = core.trend_table(view if not view.empty else tagged)
        if len(trend) > 1:
            st.line_chart(trend)
        else:
            st.bar_chart(trend)

# ----------------------------------------------------------------------------
# Tab 4: literature-survey paragraph with validated citations
# ----------------------------------------------------------------------------
with tab_survey:
    df = st.session_state.df
    results = st.session_state.results
    if df is None or not results:
        st.info("Tag some papers in tab 2 first.")
    elif not api_key:
        st.error("No GROQ_API_KEY found. See the README for setup.")
    else:
        tagged = core.build_tagged_df(df, results)
        avail = sorted({t for tags in tagged["tags"] for t in tags if t != core.UNCLASSIFIED})
        if not avail:
            st.warning("No tagged papers fit your taxonomy yet.")
        else:
            tag = st.selectbox("Choose a topic tag", avail)
            subset = core.papers_for_tag(tagged, tag)
            st.write(f"**{len(subset)}** tagged papers have this tag "
                     f"(the {core.MAX_PAPERS_IN_SURVEY} most recent are used).")
            if st.button("📝 Generate survey paragraph", type="primary"):
                template = core.load_prompt("survey.txt")
                st.session_state.survey = None
                try:
                    with st.spinner("Writing and validating citations…"):
                        text, cited = core.generate_survey(get_client(api_key), model, tag, subset, template)
                    st.session_state.survey = {"tag": tag, "text": text, "cited": cited}
                except core.SurveyRejected as exc:
                    st.error("🚫 The AI paragraph was rejected because it broke the citation rule:")
                    for p in exc.problems:
                        st.write(f"- {p}")
                except core.AIOutputError as exc:
                    st.error(f"The AI output was unusable: {exc}")
                except core.LLMError as exc:
                    st.error(str(exc))
                except ValueError as exc:
                    st.warning(str(exc))

            sv = st.session_state.survey
            if sv:
                st.subheader(f"Survey: {sv['tag']}")
                st.write(sv["text"])
                st.success("✅ Every cited paper_id was checked against your CSV.")
                st.write("**Cited papers**")
                st.dataframe(df[df["paper_id"].isin(sv["cited"])][["paper_id", "title", "year", "venue"]])
