"""Unit tests for CSV file handling, Pandas analytics, and Matplotlib charts."""

from pathlib import Path
import tempfile
import unittest

from src.analytics import filter_expenses, generate_charts, get_category_breakdown, get_summary_metrics
from src.data_manager import add_expense, delete_expense, load_expenses


class ExpenseTrackerTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.csv_path = Path(self.tmp_dir.name) / "expenses.csv"
        self.charts_dir = Path(self.tmp_dir.name) / "charts"

    def tearDown(self) -> None:
        self.tmp_dir.cleanup()

    def test_csv_crud_and_analytics(self) -> None:
        add_expense(self.csv_path, "2026-11-01", "Groceries", "Vegetables", 450.0, "UPI")
        add_expense(self.csv_path, "2026-11-02", "Transport", "Metro Card", 300.0, "UPI")
        add_expense(self.csv_path, "2026-11-03", "Groceries", "Milk & Bread", 150.0, "Cash")

        df = load_expenses(self.csv_path)
        self.assertEqual(len(df), 3)

        metrics = get_summary_metrics(df)
        self.assertEqual(metrics["total_spend"], 900.0)
        self.assertEqual(metrics["top_category"], "Groceries")
        self.assertEqual(metrics["top_category_amount"], 600.0)

        filtered = filter_expenses(df, category="Transport")
        self.assertEqual(len(filtered), 1)

        breakdown = get_category_breakdown(df)
        self.assertEqual(len(breakdown), 2)

        charts = generate_charts(df, self.charts_dir)
        for fname in charts.values():
            chart_file = self.charts_dir / fname
            self.assertTrue(chart_file.exists())
            self.assertGreater(chart_file.stat().st_size, 1000)

        self.assertTrue(delete_expense(self.csv_path, 0))
        self.assertEqual(len(load_expenses(self.csv_path)), 2)


if __name__ == "__main__":
    unittest.main()
