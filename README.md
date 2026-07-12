# Website Metrics Comparer

A beginner-friendly Streamlit app for comparing website metrics from two weekly CSV files.

## What the App Does

Upload two CSV files:

- Last week's website metrics
- This week's website metrics

The app compares matching metric names and shows:

- Last week value
- This week value
- Absolute change
- Percent change
- A simple executive summary

## Expected CSV Format

Each CSV file should have two columns: `metric` and `value`.

```csv
metric,value
sessions,10000
users,7200
page_views,30000
add_to_cart,850
orders,390
revenue,87000
conversion_rate,3.9
```

Sample files are included:

- `data/last_week.csv`
- `data/this_week.csv`

## Setup

From this project folder, create and activate a virtual environment.

This app works best on Python 3.12. If your default `python3` is newer and Streamlit crashes, use a Python 3.12 install instead.

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install the required packages:

```bash
pip install -r requirements.txt
```

The requirements file pins Streamlit and pandas to stable versions tested with this app.

## Run the App

Start Streamlit:

```bash
streamlit run app.py
```

Streamlit will show a local URL, usually:

```text
http://localhost:8501
```

Open that URL in your browser, then upload `data/last_week.csv` and `data/this_week.csv`.

## Troubleshooting

If macOS shows "Python quit unexpectedly" or the terminal shows a segmentation fault, your Python version may be too new for the installed Streamlit/Pandas stack. Use Python 3.12 and reinstall:

```bash
python3.12 -m venv .venv312
source .venv312/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Validation

The app checks for:

- Missing `metric` or `value` columns
- Blank metric names
- Non-numeric values
- Duplicate metric names within the same file
