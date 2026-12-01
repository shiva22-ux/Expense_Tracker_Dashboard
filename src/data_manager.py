"""CSV file handling module for reading, appending, and deleting expenses."""

import csv
from pathlib import Path
import pandas as pd

CSV_HEADERS = ["Date", "Category", "Description", "Amount", "Payment_Method"]

DEFAULT_CATEGORIES = [
    "Housing",
    "Groceries",
    "Utilities",
    "Transport",
    "Dining",
    "Healthcare",
    "Entertainment",
    "Shopping",
    "Education",
    "Other",
]

PAYMENT_METHODS = ["UPI", "Credit Card", "Debit Card", "Bank Transfer", "Cash"]


def initialize_csv(csv_path: Path) -> None:
    """Ensure the CSV file exists with the required header row."""
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    if not csv_path.exists() or csv_path.stat().st_size == 0:
        with csv_path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(CSV_HEADERS)


def load_expenses(csv_path: Path) -> pd.DataFrame:
    """Load expenses from CSV into a cleaned Pandas DataFrame."""
    initialize_csv(csv_path)
    df = pd.read_csv(csv_path)
    if df.empty:
        return pd.DataFrame(columns=CSV_HEADERS)

    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    df["Amount"] = pd.to_numeric(df["Amount"], errors="coerce").fillna(0.0)
    df["Category"] = df["Category"].fillna("Other").astype(str)
    df["Description"] = df["Description"].fillna("").astype(str)
    df["Payment_Method"] = df["Payment_Method"].fillna("Cash").astype(str)
    df = df.dropna(subset=["Date"]).copy()
    df["Row_ID"] = df.index
    return df.sort_values(by="Date", ascending=False).reset_index(drop=True)


def add_expense(
    csv_path: Path,
    date_str: str,
    category: str,
    description: str,
    amount: float,
    payment_method: str,
) -> None:
    """Validate and append a single expense record to the CSV file."""
    initialize_csv(csv_path)
    clean_amount = round(float(amount), 2)
    if clean_amount <= 0:
        raise ValueError("Amount must be greater than zero.")

    with csv_path.open("a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            date_str.strip(),
            category.strip(),
            description.strip(),
            f"{clean_amount:.2f}",
            payment_method.strip(),
        ])


def delete_expense(csv_path: Path, row_id: int) -> bool:
    """Delete an expense by its original CSV row index and rewrite the file."""
    initialize_csv(csv_path)
    df = pd.read_csv(csv_path)
    if row_id < 0 or row_id >= len(df):
        return False
    df = df.drop(index=row_id).reset_index(drop=True)
    df.to_csv(csv_path, index=False)
    return True
