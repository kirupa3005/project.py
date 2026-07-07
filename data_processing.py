"""
Functions for loading, cleaning, storing, and analyzing PDS-style data.
The goal is to keep logic easy to follow for beginners.
"""
import base64
from io import BytesIO
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import plotly.express as px
from django.conf import settings

from .mongo_utils import get_collection


DATASET_PATH = Path(settings.BASE_DIR) / "analysisapp" / "data" / "sample_pds_data.csv"


def load_raw_dataset():
    """Read the sample CSV file using pandas."""
    return pd.read_csv(DATASET_PATH)


def preprocess_dataframe(dataframe):
    """
    Clean the dataset:
    - normalize column names
    - handle missing values
    - create new useful columns
    """
    df = dataframe.copy()
    df.columns = [column.strip().lower() for column in df.columns]

    text_columns = ["state", "district"]
    for column in text_columns:
        df[column] = df[column].fillna("Unknown").str.strip()

    numeric_columns = [
        "year",
        "month",
        "food_allocated_tonnes",
        "food_consumed_tonnes",
        "population",
        "poverty_rate",
    ]
    for column in numeric_columns:
        df[column] = pd.to_numeric(df[column], errors="coerce")

    # Fill missing numeric values with median values to keep the dataset usable.
    for column in numeric_columns:
        df[column] = df[column].fillna(df[column].median())

    # Remove duplicate rows if any exist.
    df = df.drop_duplicates()

    # Build a month label for charts and easy reading.
    df["month"] = df["month"].astype(int)
    df["year"] = df["year"].astype(int)
    df["period"] = pd.to_datetime(
        df["year"].astype(str) + "-" + df["month"].astype(str).str.zfill(2) + "-01"
    )
    df["period_label"] = df["period"].dt.strftime("%b %Y")

    # Per capita distribution helps us spot under/over supply.
    df["food_per_capita"] = df["food_allocated_tonnes"] / df["population"]

    # A positive mismatch means allocated food is more than consumed food.
    df["allocation_consumption_gap"] = (
        df["food_allocated_tonnes"] - df["food_consumed_tonnes"]
    )

    # Use NumPy to create a simple label for quick interpretation.
    df["supply_flag"] = np.where(
        df["allocation_consumption_gap"] > 200,
        "Possible Oversupply",
        "Balanced",
    )
    return df


def store_processed_data(df):
    """Store cleaned records in MongoDB."""
    collection = get_collection()
    collection.delete_many({})
    records = df.to_dict("records")
    if records:
        collection.insert_many(records)
    return len(records)


def fetch_processed_data():
    """Read the processed dataset from MongoDB and convert it back into a DataFrame."""
    collection = get_collection()
    records = list(collection.find({}, {"_id": 0}))
    if not records:
        return pd.DataFrame()
    df = pd.DataFrame(records)
    df["period"] = pd.to_datetime(df["period"])
    return df


def get_statewise_distribution(df):
    statewise = (
        df.groupby("state", as_index=False)["food_allocated_tonnes"]
        .sum()
        .sort_values(by="food_allocated_tonnes", ascending=False)
    )
    return statewise


def get_districtwise_comparison(df):
    districtwise = (
        df.groupby(["state", "district"], as_index=False)["food_allocated_tonnes"]
        .sum()
        .sort_values(by="food_allocated_tonnes", ascending=False)
    )
    return districtwise


def get_time_trends(df):
    trend = (
        df.groupby("period_label", as_index=False)["food_allocated_tonnes"]
        .sum()
    )
    trend["period"] = pd.to_datetime(trend["period_label"], format="%b %Y")
    trend = trend.sort_values(by="period")
    return trend


def get_correlation_values(df):
    """Calculate beginner-friendly correlation values."""
    population_corr = df["food_allocated_tonnes"].corr(df["population"])
    poverty_corr = df["food_allocated_tonnes"].corr(df["poverty_rate"])
    return {
        "food_population_corr": round(float(population_corr), 3),
        "food_poverty_corr": round(float(poverty_corr), 3),
    }


def detect_inefficiencies(df):
    """
    Identify regions that may be under-supplied, over-supplied,
    or have a large mismatch between allocation and consumption.
    """
    under_threshold = df["food_per_capita"].quantile(0.25)
    over_threshold = df["food_per_capita"].quantile(0.75)
    gap_threshold = df["allocation_consumption_gap"].quantile(0.75)

    under_supplied = df[df["food_per_capita"] <= under_threshold][
        ["state", "district", "food_per_capita"]
    ].sort_values(by="food_per_capita")

    over_supplied = df[df["food_per_capita"] >= over_threshold][
        ["state", "district", "food_per_capita"]
    ].sort_values(by="food_per_capita", ascending=False)

    mismatch_regions = df[df["allocation_consumption_gap"] >= gap_threshold][
        ["state", "district", "allocation_consumption_gap"]
    ].sort_values(by="allocation_consumption_gap", ascending=False)

    insights = []
    if not under_supplied.empty:
        row = under_supplied.iloc[0]
        insights.append(
            f"{row['district']}, {row['state']} appears under-supplied with very low food per capita."
        )
    if not over_supplied.empty:
        row = over_supplied.iloc[0]
        insights.append(
            f"{row['district']}, {row['state']} appears over-supplied compared with other regions."
        )
    if not mismatch_regions.empty:
        row = mismatch_regions.iloc[0]
        insights.append(
            f"{row['district']}, {row['state']} shows a high allocation-consumption gap."
        )

    if not insights:
        insights.append("No major inefficiency patterns were found in the current sample data.")

    return {
        "under_supplied": under_supplied.head(5).to_dict("records"),
        "over_supplied": over_supplied.head(5).to_dict("records"),
        "mismatch_regions": mismatch_regions.head(5).to_dict("records"),
        "insights": insights,
    }


def create_plotly_bar(statewise_df):
    fig = px.bar(
        statewise_df,
        x="state",
        y="food_allocated_tonnes",
        title="State-wise Total Food Distribution",
        color="food_allocated_tonnes",
        color_continuous_scale="Tealgrn",
    )
    fig.update_layout(margin=dict(l=20, r=20, t=50, b=20))
    return fig.to_html(full_html=False)


def create_plotly_line(trend_df):
    fig = px.line(
        trend_df,
        x="period_label",
        y="food_allocated_tonnes",
        title="Food Distribution Trend Over Time",
        markers=True,
    )
    fig.update_layout(margin=dict(l=20, r=20, t=50, b=20))
    return fig.to_html(full_html=False)


def create_plotly_pie(statewise_df):
    fig = px.pie(
        statewise_df,
        names="state",
        values="food_allocated_tonnes",
        title="Distribution Share by State",
    )
    fig.update_layout(margin=dict(l=20, r=20, t=50, b=20))
    return fig.to_html(full_html=False)


def create_matplotlib_correlation_plot(df):
    """
    Create a simple scatter plot image and return it as a base64 string
    so it can be shown directly in HTML.
    """
    fig, axes = plt.subplots(1, 2, figsize=(12, 4))

    axes[0].scatter(df["population"], df["food_allocated_tonnes"], color="#15616d")
    axes[0].set_title("Food vs Population")
    axes[0].set_xlabel("Population")
    axes[0].set_ylabel("Food Allocated (Tonnes)")

    axes[1].scatter(df["poverty_rate"], df["food_allocated_tonnes"], color="#ff7d00")
    axes[1].set_title("Food vs Poverty Rate")
    axes[1].set_xlabel("Poverty Rate (%)")
    axes[1].set_ylabel("Food Allocated (Tonnes)")

    plt.tight_layout()
    buffer = BytesIO()
    plt.savefig(buffer, format="png")
    plt.close(fig)
    buffer.seek(0)
    return base64.b64encode(buffer.read()).decode("utf-8")


def build_dashboard_data(df):
    """Prepare all analysis outputs needed by the dashboard."""
    statewise = get_statewise_distribution(df)
    districtwise = get_districtwise_comparison(df)
    trend = get_time_trends(df)
    correlations = get_correlation_values(df)
    inefficiency_data = detect_inefficiencies(df)

    top_states = statewise.head(5).to_dict("records")
    total_distribution = round(float(df["food_allocated_tonnes"].sum()), 2)
    avg_per_capita = round(float(df["food_per_capita"].mean()), 6)
    avg_gap = round(float(df["allocation_consumption_gap"].mean()), 2)

    summary_points = [
        f"Total food distributed in the dataset is {total_distribution} tonnes.",
        f"Average food per capita is {avg_per_capita} tonnes per person.",
        f"Average allocation-consumption gap is {avg_gap} tonnes.",
    ]

    return {
        "bar_chart": create_plotly_bar(statewise),
        "line_chart": create_plotly_line(trend),
        "pie_chart": create_plotly_pie(statewise),
        "correlation_plot": create_matplotlib_correlation_plot(df),
        "statewise_data": statewise.to_dict("records"),
        "districtwise_data": districtwise.head(10).to_dict("records"),
        "top_states": top_states,
        "correlations": correlations,
        "inefficiency_data": inefficiency_data,
        "summary_points": summary_points,
    }
