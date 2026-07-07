"""Views for loading data and showing the dashboard."""
from django.contrib import messages
from django.shortcuts import redirect, render
from pymongo.errors import PyMongoError

from .data_processing import (
    build_dashboard_data,
    fetch_processed_data,
    load_raw_dataset,
    preprocess_dataframe,
    store_processed_data,
)


def home(request):
    """Home page with a quick project introduction."""
    return render(request, "analysisapp/home.html")


def load_data(request):
    """
    Load the CSV file, clean it with pandas, and store it into MongoDB.
    This keeps the data-preparation step separate and easy to understand.
    """
    try:
        raw_df = load_raw_dataset()
        cleaned_df = preprocess_dataframe(raw_df)
        total_records = store_processed_data(cleaned_df)
        messages.success(
            request,
            f"Data loaded successfully. {total_records} cleaned records were stored in MongoDB.",
        )
    except PyMongoError as error:
        messages.error(
            request,
            "Could not connect to MongoDB. Start MongoDB and try again. "
            f"Technical error: {error}"
        )
    except Exception as error:
        messages.error(request, f"Unexpected error while loading data: {error}")

    return redirect("dashboard")


def dashboard(request):
    """Display analysis results, charts, and insights."""
    try:
        df = fetch_processed_data()
        if df.empty:
            messages.info(
                request,
                "No processed data found in MongoDB yet. Click 'Load Sample Data' first.",
            )
            return render(request, "analysisapp/dashboard.html", {"data_loaded": False})

        dashboard_data = build_dashboard_data(df)
        dashboard_data["data_loaded"] = True
        return render(request, "analysisapp/dashboard.html", dashboard_data)
    except PyMongoError as error:
        messages.error(
            request,
            "Could not read data from MongoDB. Make sure your MongoDB server is running. "
            f"Technical error: {error}"
        )
        return render(request, "analysisapp/dashboard.html", {"data_loaded": False})
