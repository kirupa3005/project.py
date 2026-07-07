# Food Distribution and Public Distribution System (PDS) Analysis

This is a beginner-friendly Django project that analyzes food distribution data using:

- Django
- MongoDB with `pymongo`
- Pandas and NumPy
- Matplotlib and Plotly
- HTML, CSS, and basic JavaScript

## Project Structure

```text
PYTHON/
|-- manage.py
|-- requirements.txt
|-- README.md
|-- pds_project/
|   |-- __init__.py
|   |-- asgi.py
|   |-- settings.py
|   |-- urls.py
|   `-- wsgi.py
`-- analysisapp/
    |-- __init__.py
    |-- admin.py
    |-- apps.py
    |-- data_processing.py
    |-- models.py
    |-- mongo_utils.py
    |-- tests.py
    |-- urls.py
    |-- views.py
    |-- data/
    |   `-- sample_pds_data.csv
    |-- static/
    |   `-- analysisapp/
    |       |-- css/
    |       |   `-- style.css
    |       `-- js/
    |           `-- main.js
    `-- templates/
        `-- analysisapp/
            |-- dashboard.html
            `-- home.html
```

## Features

- Load and clean CSV data using Pandas
- Handle missing values with `fillna()`
- Store cleaned data in MongoDB
- Analyze:
  - state-wise total food distribution
  - district-wise comparison
  - per capita food distribution
  - time-based trends
- Calculate correlations:
  - food distribution vs population
  - food distribution vs poverty
- Detect inefficiencies:
  - under-supplied regions
  - over-supplied regions
  - allocation-consumption mismatch
- Show results in a dashboard with bar, line, and pie charts

## Install Required Libraries

```bash
pip install -r requirements.txt
```

## MongoDB Setup

Make sure MongoDB is installed and running locally.

Default connection used in `settings.py`:

```python
MONGODB_SETTINGS = {
    "uri": "mongodb://localhost:27017/",
    "database": "pds_analysis_db",
    "collection": "food_distribution",
}
```

If needed, set a custom environment variable:

```bash
export MONGODB_URI="mongodb://localhost:27017/"
```

## Run the Project Step by Step

1. Install Python packages:

   ```bash
   pip install -r requirements.txt
   ```

2. Start MongoDB on your machine.

3. Run Django migrations:

   ```bash
   python manage.py migrate
   ```

4. Start the development server:

   ```bash
   python manage.py runserver
   ```

5. Open your browser:

   ```text
   http://127.0.0.1:8000/
   ```

6. Click **Load Sample Data**.

7. Open the dashboard to view charts and insights.

## Sample Dataset

The sample dataset is available here:

- `analysisapp/data/sample_pds_data.csv`

You can replace it later with a Kaggle dataset that has similar columns.

## Beginner Notes

- Django handles pages and URLs.
- Pandas handles CSV loading and preprocessing.
- MongoDB stores the cleaned records.
- Plotly creates interactive charts.
- Matplotlib creates a simple correlation image.

## Important

This project uses a sample CSV bundled with the code so it is easy to run.
If you want to use a Kaggle dataset, update the CSV file with similar columns:

- `state`
- `district`
- `year`
- `month`
- `food_allocated_tonnes`
- `food_consumed_tonnes`
- `population`
- `poverty_rate`
