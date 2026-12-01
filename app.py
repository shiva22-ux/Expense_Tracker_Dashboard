"""Flask web application for Personal Expense Tracker & Analytics Dashboard."""

from datetime import date
from pathlib import Path
from flask import Flask, flash, jsonify, redirect, render_template, request, send_file, url_for

from src.analytics import filter_expenses, generate_charts, get_category_breakdown, get_summary_metrics
from src.data_manager import DEFAULT_CATEGORIES, PAYMENT_METHODS, add_expense, delete_expense, load_expenses

BASE_DIR = Path(__file__).resolve().parent
CSV_PATH = BASE_DIR / "data" / "expenses.csv"
CHARTS_DIR = BASE_DIR / "static" / "charts"

app = Flask(__name__)
app.secret_key = "dev-secret-key-change-in-production"


@app.route("/", methods=["GET"])
def index():
    """Render the main expense tracker and analytics dashboard."""
    selected_category = request.args.get("category", "All")
    start_date = request.args.get("start_date", "")
    end_date = request.args.get("end_date", "")

    df = load_expenses(CSV_PATH)
    filtered_df = filter_expenses(df, selected_category, start_date, end_date)
    metrics = get_summary_metrics(filtered_df)
    breakdown = get_category_breakdown(filtered_df).to_dict(orient="records")
    charts = generate_charts(filtered_df, CHARTS_DIR)

    records = []
    if not filtered_df.empty:
        display_df = filtered_df.copy()
        display_df["Date"] = display_df["Date"].dt.strftime("%Y-%m-%d")
        records = display_df.to_dict(orient="records")

    return render_template(
        "index.html",
        metrics=metrics,
        breakdown=breakdown,
        records=records,
        charts=charts,
        categories=DEFAULT_CATEGORIES,
        payment_methods=PAYMENT_METHODS,
        selected_category=selected_category,
        start_date=start_date,
        end_date=end_date,
        today=date.today().isoformat(),
    )


@app.route("/add", methods=["POST"])
def add():
    """Handle form submission to add a new expense to the CSV file."""
    date_str = request.form.get("date", "").strip()
    category = request.form.get("category", "Other").strip()
    description = request.form.get("description", "").strip()
    amount = request.form.get("amount", "").strip()
    payment_method = request.form.get("payment_method", "UPI").strip()

    if not date_str or not description or not amount:
        flash("Please fill in date, description, and amount.", "error")
        return redirect(url_for("index"))

    try:
        add_expense(CSV_PATH, date_str, category, description, float(amount), payment_method)
        flash("Expense added successfully.", "success")
    except ValueError as exc:
        flash(f"Invalid input: {exc}", "error")

    return redirect(url_for("index"))


@app.route("/delete/<int:row_id>", methods=["POST"])
def delete(row_id: int):
    """Delete an expense entry by its original CSV row index."""
    if delete_expense(CSV_PATH, row_id):
        flash("Expense removed.", "success")
    else:
        flash("Expense entry not found.", "error")
    return redirect(url_for("index"))


@app.route("/export", methods=["GET"])
def export_csv():
    """Download the raw expenses CSV file."""
    load_expenses(CSV_PATH)
    return send_file(CSV_PATH, as_attachment=True, download_name="expenses.csv")


@app.route("/api/summary", methods=["GET"])
def api_summary():
    """Return JSON analytics summary for programmatic consumption."""
    df = load_expenses(CSV_PATH)
    return jsonify({
        "metrics": get_summary_metrics(df),
        "category_breakdown": get_category_breakdown(df).to_dict(orient="records"),
    })


if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
