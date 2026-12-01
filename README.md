# Expense_Tracker_Dashboard

Personal Expense Tracker & Analytics Dashboard built with **Flask**, **Pandas**, **Matplotlib**, and **CSV** file storage.

## Syllabus Alignment (Codec Technologies Python)
- **File Handling (CSV):** Persistent storage in `data/expenses.csv` with automated header initialization, validation, row insertion, deletion, and CSV export (`src/data_manager.py`).
- **Data Analysis & Visualization (Pandas / Matplotlib):** Group-by aggregations, date filtering, KPI metrics, and automated PNG chart generation for category distribution, monthly trends, and payment methods (`src/analytics.py`).
- **Web Application Development (Flask):** Multi-route Flask server (`app.py`) with Jinja2 templates (`templates/index.html`), static CSS styling, form handling, flash messages, and a `/api/summary` JSON endpoint.

## Project Structure
```text
Expense_Tracker_Dashboard/
├── app.py                  # Flask application & routes
├── requirements.txt        # Python dependencies
├── data/
│   └── expenses.csv        # Sample expense dataset
├── src/
│   ├── data_manager.py     # CSV CRUD operations
│   └── analytics.py        # Pandas metrics & Matplotlib charts
├── static/
│   ├── css/style.css       # Dashboard styling
│   └── charts/             # Generated Matplotlib PNGs
├── templates/
│   └── index.html          # Main dashboard UI
└── tests/
    └── test_analytics.py   # Unit tests
```

## Local Setup & Run
```bash
python -m venv .venv
source .venv/bin/activate   # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py
```
Open `http://127.0.0.1:5000` in your browser.

## Run Tests
```bash
python -m unittest discover -s tests -v
```

## Push to GitHub
```bash
git init
git add .
git commit -m "Initial commit: Personal Expense Tracker & Analytics Dashboard"
git branch -M main
git remote add origin https://github.com/<your-username>/Expense_Tracker_Dashboard.git
git push -u origin main
```
