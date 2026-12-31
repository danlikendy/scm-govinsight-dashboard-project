"""Run with streamlit run local_app.py."""

import pandas as pd
import streamlit as st

from scenarios import domestic_share, economics, portfolio, projects

st.set_page_config(page_title="SCM | Scenario lab", layout="wide")
st.title("SCM implementation scenarios")
st.info(
    "Synthetic data · January 2024 – December 2025. All amounts are in millions of RUB. No market or causal estimates."
)


def metrics(result):
    a, b, c = st.columns(3)
    a.metric("Net upfront cost", f"{result.upfront:,.1f}")
    b.metric(
        "Three-year recipient ROI",
        f"{result.roi:.1%}" if result.roi is not None else "Undefined",
    )
    c.metric(
        "Simple payback",
        f"{result.payback:.2f} years"
        if result.payback is not None
        else ("No upfront cost" if not result.upfront else "Never at this rate"),
    )


def overview():
    frame = pd.DataFrame(projects())
    a, b, c = st.columns(3)
    months = a.slider("Months ending December 2025", 1, 24, 12)
    region = b.selectbox("Region", ["All", *sorted(frame.region.unique())])
    sector = c.selectbox("Industry", ["All", *sorted(frame.industry.unique())])
    window = sorted(frame.month.unique())[-months:]
    cohort = frame[frame.month.isin(window) & frame.stage.eq("Live")]
    if region != "All":
        cohort = cohort[cohort.region.eq(region)]
    if sector != "All":
        cohort = cohort[cohort.industry.eq(sector)]
    if cohort.empty:
        st.warning("No live installations match these filters.")
        return
    st.subheader(
        f"{len(cohort)} live installations · {cohort.domestic.mean():.1%} domestic"
    )
    st.caption(
        "The filters apply to all charts and cash flows in this tab. Pilots and planned projects are excluded."
    )
    metrics(portfolio(cohort.to_dict("records")))
    st.caption(
        "A three-year projection from each launch, assuming constant annual savings and costs. Grants reduce recipient outlay. No discounting or residual value."
    )
    trend = cohort.groupby(["month", "domestic"]).size().unstack(fill_value=0)
    trend = trend.reindex(index=window, columns=[True, False], fill_value=0)
    trend.columns = ["Domestic", "Foreign"]
    st.bar_chart(trend, x_label="Launch month", y_label="Installations")
    for box, key in zip(st.columns(2), ["region", "industry"]):
        box.subheader(key.capitalize())
        summary = cohort.groupby(key).agg(
            live=("id", "size"), domestic=("domestic", "sum"), grants=("grant", "sum")
        )
        box.dataframe(summary)
    st.subheader("Illustrative support programs")
    programs = []
    for name, group in cohort.groupby("program"):
        result = portfolio(group.to_dict("records"))
        programs.append(
            {
                "Program": name,
                "Live projects": len(group),
                "Grants": group.grant.sum(),
                "Net upfront": result.upfront,
                "Annual net": result.annual_net,
                "Three-year ROI (%)": round(100 * result.roi, 1)
                if result.roi is not None
                else None,
            }
        )
    st.dataframe(pd.DataFrame(programs), hide_index=True)
    st.download_button(
        "Download selected synthetic rows",
        cohort.to_csv(index=False),
        "synthetic_scm.csv",
        "text/csv",
    )
    with st.expander("Inspect the selected projects"):
        st.dataframe(cohort, hide_index=True)


def simulate():
    st.subheader("Independent project assumptions")
    st.caption(
        "These inputs are separate from the filtered portfolio. Compare cash flows with and without an upfront grant."
    )
    a, b = st.columns(2)
    capex = a.slider("Initial investment", 1, 50, 10)
    rate = a.slider("Grant (% of initial investment)", 0, 100, 20)
    savings = b.slider("Annual gross savings", 0, 30, 5)
    cost = b.slider("Annual operating cost", 0, 30, 2)
    st.write("Without support")
    metrics(economics(capex, savings, cost))
    st.write("With support")
    metrics(economics(capex, savings, cost, capex * rate / 100))
    st.caption(
        "Simple payback extrapolates beyond three years if necessary. A grant changes who pays. It does not establish additional savings."
    )
    st.subheader("Installed base of 100 systems")
    initial = st.slider("Domestic systems at start", 0, 100, 30)
    replacements = st.slider("Requested replacements", 0, 100, 10)
    additions = st.slider("New domestic systems", 0, 100, 20)
    share, used = domestic_share(initial, replacements, additions)
    st.metric(
        "Final domestic share",
        f"{share:.1%}",
        f"{100 * share - initial:+.1f} percentage points",
    )
    st.caption(
        f"{used} replacements applied · {100 + additions} systems after expansion"
    )


def sources():
    st.subheader("External source diagnostics")
    st.write(
        "Optional network requests. Counts below are parsed records, never dashboard inputs. An empty response can reflect an unavailable service or a changed page format."
    )
    if st.button("Check four public sources"):
        from data_sources import DataAggregator

        with st.spinner("Checking sources…"):
            records = DataAggregator().collect_all_data()
        st.session_state["source_counts"] = {
            key: len(rows) for key, rows in records.items()
        }
    for key, n in st.session_state.get("source_counts", {}).items():
        st.text(f"{key} · {n} parsed records" if n else f"{key} · no verified records")


for tab, render in zip(
    st.tabs(["Live cohort", "What if", "Sources"]), [overview, simulate, sources]
):
    with tab:
        render()
