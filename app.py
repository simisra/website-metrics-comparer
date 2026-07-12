import pandas as pd
import streamlit as st


REQUIRED_COLUMNS = {"metric", "value"}


def load_metrics(uploaded_file):
    """Read and validate one uploaded metrics CSV file."""
    try:
        data = pd.read_csv(uploaded_file)
    except Exception as error:
        return None, f"Could not read the CSV file. Details: {error}"

    missing_columns = REQUIRED_COLUMNS - set(data.columns)
    if missing_columns:
        missing_list = ", ".join(sorted(missing_columns))
        return None, f"The CSV is missing required column(s): {missing_list}"

    # Keep only the columns this beginner app needs.
    data = data[["metric", "value"]].copy()

    if data["metric"].isna().any() or (data["metric"].astype(str).str.strip() == "").any():
        return None, "Every row must have a metric name."

    data["metric"] = data["metric"].astype(str).str.strip()
    data["value"] = pd.to_numeric(data["value"], errors="coerce")

    if data["value"].isna().any():
        return None, "Every value must be a valid number."

    if data["metric"].duplicated().any():
        return None, "Metric names must be unique within each CSV file."

    return data, None


def compare_metrics(last_week, this_week):
    """Compare two metric tables by metric name."""
    comparison = pd.merge(
        last_week,
        this_week,
        on="metric",
        how="outer",
        suffixes=("_last_week", "_this_week"),
    )

    comparison["absolute_change"] = (
        comparison["value_this_week"] - comparison["value_last_week"]
    )

    comparison["percent_change"] = (
        comparison["absolute_change"] / comparison["value_last_week"] * 100
    )

    # A missing metric or a zero last-week value cannot have a useful percent change.
    comparison.loc[
        comparison["value_last_week"].isna() | (comparison["value_last_week"] == 0),
        "percent_change",
    ] = pd.NA

    return comparison.sort_values("metric").reset_index(drop=True)


def format_percent(value):
    """Format percent changes for the table."""
    if pd.isna(value):
        return "N/A"
    return f"{value:.1f}%"


def format_number(value):
    """Format metric values for easy reading."""
    if pd.isna(value):
        return "N/A"
    return f"{value:,.2f}"


def build_summary(comparison):
    """Create a short plain-English executive summary."""
    matched_metrics = comparison.dropna(subset=["value_last_week", "value_this_week"])

    if matched_metrics.empty:
        return [
            "No matching metrics were found between the two files.",
            "Check that both CSV files use the same metric names.",
        ]

    increased = (matched_metrics["absolute_change"] > 0).sum()
    decreased = (matched_metrics["absolute_change"] < 0).sum()
    unchanged = (matched_metrics["absolute_change"] == 0).sum()

    biggest_gain = matched_metrics.loc[matched_metrics["absolute_change"].idxmax()]
    biggest_drop = matched_metrics.loc[matched_metrics["absolute_change"].idxmin()]

    summary = [
        f"{len(matched_metrics)} metrics were compared.",
        f"{increased} increased, {decreased} decreased, and {unchanged} stayed the same.",
        (
            f"Biggest absolute gain: {biggest_gain['metric']} "
            f"({biggest_gain['absolute_change']:,.2f})."
        ),
    ]

    if biggest_drop["absolute_change"] < 0:
        summary.append(
            f"Biggest absolute drop: {biggest_drop['metric']} "
            f"({biggest_drop['absolute_change']:,.2f})."
        )

    return summary


st.set_page_config(page_title="Website Metrics Comparer", layout="wide")

st.title("Website Metrics Comparer")
st.write("Upload last week's and this week's website metrics CSV files to compare results.")

with st.expander("Expected CSV format"):
    st.code(
        """metric,value
sessions,10000
users,7200
page_views,30000
add_to_cart,850
orders,390
revenue,87000
conversion_rate,3.9""",
        language="csv",
    )

left_column, right_column = st.columns(2)

with left_column:
    last_week_file = st.file_uploader("Last week's CSV", type="csv")

with right_column:
    this_week_file = st.file_uploader("This week's CSV", type="csv")

if last_week_file and this_week_file:
    last_week_data, last_week_error = load_metrics(last_week_file)
    this_week_data, this_week_error = load_metrics(this_week_file)

    if last_week_error:
        st.error(f"Last week's file has a problem: {last_week_error}")

    if this_week_error:
        st.error(f"This week's file has a problem: {this_week_error}")

    if last_week_data is not None and this_week_data is not None:
        results = compare_metrics(last_week_data, this_week_data)

        missing_last_week = results[results["value_last_week"].isna()]["metric"].tolist()
        missing_this_week = results[results["value_this_week"].isna()]["metric"].tolist()

        if missing_last_week:
            st.warning(
                "These metrics are only in this week's file: "
                + ", ".join(missing_last_week)
            )

        if missing_this_week:
            st.warning(
                "These metrics are only in last week's file: "
                + ", ".join(missing_this_week)
            )

        st.subheader("Executive Summary")
        for summary_line in build_summary(results):
            st.write(f"- {summary_line}")

        st.subheader("Metric Comparison")

        display_results = results.copy()
        display_results["percent_change"] = display_results["percent_change"].apply(
            format_percent
        )

        display_results = display_results.rename(
            columns={
                "metric": "Metric",
                "value_last_week": "Last Week",
                "value_this_week": "This Week",
                "absolute_change": "Absolute Change",
                "percent_change": "Percent Change",
            }
        )

        # For this small beginner app, a simple table is enough and easy to read.
        display_results["Last Week"] = display_results["Last Week"].apply(format_number)
        display_results["This Week"] = display_results["This Week"].apply(format_number)
        display_results["Absolute Change"] = display_results["Absolute Change"].apply(
            format_number
        )

        st.markdown(display_results.to_html(index=False), unsafe_allow_html=True)
else:
    st.info("Upload both CSV files to see the comparison.")
