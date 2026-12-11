
import httpx
import pandas as pd
import streamlit as st


API_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="AgentTrace AI Dashboard",
    page_icon="🔎",
    layout="wide",
)

st.title("🔎 AgentTrace AI")
st.caption("Observable, Evaluated and Optimized AI Research Agent")

st.sidebar.header("Dashboard")
auto_refresh = st.sidebar.checkbox("Refresh data on rerun", value=False)

if auto_refresh:
    st.sidebar.caption("Data refreshes when the page reruns.")

# --------------------------------------------------
# API CONNECTION
# --------------------------------------------------

@st.cache_data(ttl=5)
def get_health():
    response = httpx.get(f"{API_URL}/health", timeout=10)
    response.raise_for_status()
    return response.json()


@st.cache_data(ttl=5)
def get_runs():
    response = httpx.get(
        f"{API_URL}/runs",
        params={"limit": 100},
        timeout=10,
    )
    response.raise_for_status()
    return response.json()


def get_run_details(run_id):
    response = httpx.get(
        f"{API_URL}/runs/{run_id}",
        timeout=10,
    )
    response.raise_for_status()
    return response.json()


def submit_research(question, expected_facts):
    payload = {"question": question}

    if expected_facts:
        payload["expected_facts"] = expected_facts

    response = httpx.post(
        f"{API_URL}/research",
        json=payload,
        timeout=300,
    )
    response.raise_for_status()
    return response.json()


try:
    health = get_health()
    data = get_runs()

except httpx.HTTPError as error:
    st.error(
        "Cannot connect to AgentTrace AI API. "
        "Start the FastAPI server in another terminal."
    )
    st.code(
        "uvicorn agenttrace.api.main:app --reload"
    )
    st.caption(f"Connection details: {error}")
    st.stop()

# --------------------------------------------------
# SYSTEM STATUS
# --------------------------------------------------

st.subheader("System Status")

col1, col2, col3 = st.columns(3)

col1.metric("API Status", health.get("status", "Unknown").upper())
col2.metric("Database", health.get("database", "Unknown").upper())
col3.metric("Stored Research Runs", health.get("stored_runs", 0))

st.divider()

# --------------------------------------------------
# RESEARCH METRICS
# --------------------------------------------------

runs = data.get("runs", [])
total_runs = data.get("total", 0)

df = pd.DataFrame(runs)

st.subheader("Research Performance")

if not df.empty:
    durations = (
        df["total_duration_ns"].dropna()
        if "total_duration_ns" in df
        else pd.Series(dtype=float)
    )

    average_latency = (
        durations.mean() / 1_000_000_000
        if not durations.empty
        else 0
    )

    prompt_tokens = (
        df["prompt_tokens"].dropna().mean()
        if "prompt_tokens" in df and df["prompt_tokens"].notna().any()
        else 0
    )

    completion_tokens = (
        df["completion_tokens"].dropna().mean()
        if "completion_tokens" in df and df["completion_tokens"].notna().any()
        else 0
    )

    coverage = (
        df["answer_coverage"].dropna().mean() * 100
        if "answer_coverage" in df and df["answer_coverage"].notna().any()
        else None
    )

    evaluated = (
        df["evaluation_passed"].dropna()
        if "evaluation_passed" in df
        else pd.Series(dtype=bool)
    )

    pass_rate = (
        evaluated.astype(float).mean() * 100
        if not evaluated.empty
        else None
    )

    c1, c2, c3 = st.columns(3)
    c1.metric("Average Latency", f"{average_latency:.2f} sec")
    c2.metric("Average Prompt Tokens", f"{prompt_tokens:.0f}")
    c3.metric("Average Completion Tokens", f"{completion_tokens:.0f}")

    c4, c5, c6 = st.columns(3)
    c4.metric(
        "Average Answer Coverage",
        f"{coverage:.1f}%" if coverage is not None else "N/A",
    )
    c5.metric(
        "Evaluation Pass Rate",
        f"{pass_rate:.1f}%" if pass_rate is not None else "N/A",
    )
    c6.metric("Runs Retrieved", len(df))

    st.caption(
        "Metrics are calculated from the most recent 100 stored runs. "
        "Coverage is based on exact expected-fact matching, not semantic quality."
    )

    st.divider()

    # --------------------------------------------------
    # HISTORY
    # --------------------------------------------------

    st.subheader("Recent Research Runs")

    display_df = df.copy()

    if "total_duration_ns" in display_df:
        display_df["latency_seconds"] = (
            display_df["total_duration_ns"] / 1_000_000_000
        ).round(2)

    columns = [
        column for column in [
            "id",
            "created_at",
            "question",
            "model",
            "latency_seconds",
            "prompt_tokens",
            "completion_tokens",
            "answer_coverage",
            "evaluation_passed",
        ]
        if column in display_df.columns
    ]

    st.dataframe(
        display_df[columns],
        use_container_width=True,
        hide_index=True,
    )

    # --------------------------------------------------
    # RUN DETAILS
    # --------------------------------------------------

    st.subheader("Research Run Details")

    run_ids = df["id"].tolist()

    selected_run = st.selectbox(
        "Select a research run",
        run_ids,
    )

    if selected_run is not None:
        try:
            details = get_run_details(int(selected_run))

            st.markdown("**Research Question**")
            st.write(details.get("question", ""))

            st.markdown("**Generated Answer**")
            st.write(details.get("answer", ""))

            evaluation = details.get("evaluation")

            if evaluation:
                st.markdown("**Evaluation Results**")

                e1, e2, e3 = st.columns(3)

                e1.metric(
                    "Answer Coverage",
                    f"{evaluation.get('answer_coverage', 0) * 100:.1f}%",
                )

                e2.metric(
                    "Expected-Fact Retrieval Coverage",
                    f"{evaluation.get('retrieval_relevance', 0) * 100:.1f}%",
                )

                passed = evaluation.get("passed")

                e3.metric(
                    "Evaluation",
                    "PASSED" if passed else "FAILED",
                )

            else:
                st.info("This run did not include an evaluation.")

            with st.expander("View source documents"):
                st.json(details.get("sources", []))

        except httpx.HTTPError as error:
            st.error(f"Could not retrieve run details: {error}")

else:
    st.info("No research runs have been recorded yet.")

st.divider()

# --------------------------------------------------
# NEW RESEARCH
# --------------------------------------------------

st.subheader("Run New Research")

with st.form("research_form"):
    question = st.text_area(
        "Research question",
        placeholder="What are the main components of an AI research agent?",
    )

    facts_text = st.text_area(
        "Expected facts (optional, one per line)",
        placeholder="Language Model\nKnowledge Retrieval\nObservability",
    )

    submitted = st.form_submit_button("Run Research")

    if submitted:
        if not question.strip():
            st.warning("Please enter a research question.")
        else:
            expected_facts = [
                fact.strip()
                for fact in facts_text.splitlines()
                if fact.strip()
            ]

            with st.spinner("Research agent is working..."):
                try:
                    result = submit_research(
                        question.strip(),
                        expected_facts,
                    )

                    st.success(
                        f"Research completed successfully. "
                        f"Run ID: {result.get('run_id')}"
                    )

                    st.markdown("**Research Answer**")
                    st.write(result.get("answer", ""))

                    if result.get("evaluation"):
                        st.markdown("**Evaluation**")
                        st.json(result["evaluation"])

                    get_health.clear()
                    get_runs.clear()

                except httpx.HTTPStatusError as error:
                    st.error(
                        f"API returned an error: "
                        f"{error.response.text}"
                    )

                except httpx.HTTPError as error:
                    st.error(f"Research request failed: {error}")

st.divider()

st.caption(
    "AgentTrace AI | FastAPI • Ollama • Sentry • SQLite • Streamlit"
)
