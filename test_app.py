import unittest
import json
import os
import tempfile
from main import ExpenseTracker
import tkinter as tk

# Чтобы тесты работали без реального окна
class TestExpenseTracker(unittest.TestCase):

    def setUp(self):
        self.root = tk.Tk()
        self.root.withdraw() # Прячем окно
        self.temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".json")
        self.original_data_file = 'expenses.json' # сохраним имя
        # Подменяем файл данных для тестов
        import main
        main.DATA_FILE = self.temp_file.name
        self.app = ExpenseTracker(self.root)

    def tearDown(self):
        self.root.destroy()
        self.temp_file.close()
        os.unlink(self.temp_file.name)

    def test_validate_date_correct(self):
        self.assertTrue(self.app.validate_date("2024-12-31"))
        self.assertTrue(self.app.validate_date("2020-02-29")) # високосный

    def test_validate_date_incorrect(self):
        self.assertFalse(self.app.validate_date("31-12-2024"))
        self.assertFalse(self.app.validate_date("2024/12/31"))
        self.assertFalse(self.app.validate_date("abc"))
        self.assertFalse(self.app.validate_date("2024-13-01"))

    def test_add_expense_success(self):
        self.app.amount_entry.insert(0, "100.50")
        self.app.category_var.set("Транспорт")
        self.app.date_entry.delete(0, tk.END)
        self.app.date_entry.insert(0, "2024-10-01")
        self.app.add_expense()
        self.assertEqual(len(self.app.expenses), 1)
        self.assertEqual(self.app.expenses[0]["amount"], 100.50)

    def test_add_expense_invalid_amount(self):
        self.app.amount_entry.insert(0, "-50")
        self.app.add_expense()
        self.assertEqual(len(self.app.expenses), 0)

    def test_add_expense_invalid_date(self):
        self.app.date_entry.delete(0, tk.END)
        self.app.date_entry.insert(0, "01-01-2024")
        self.app.add_expense()
        self.assertEqual(len(self.app.expenses), 0)

    def test_filter_by_category(self):
        self.app.expenses = [
            {"amount": 10, "category": "Еда", "date": "2024-01-01"},
            {"amount": 20, "category": "Транспорт", "date": "2024-01-02"},
        ]
        self.app.filter_category_var.set("Транспорт")
        filtered = self.app.get_filtered_expenses()
        self.assertEqual(len(filtered), 1)

    def test_filter_by_date_range(self):
        self.app.expenses = [
            {"amount": 10, "category": "Еда", "date": "2024-05-01"},
            {"amount": 30, "category": "Еда", "date": "2024-05-30"},
            {"amount": 60, "category": "Еда", "date": "2024-06-15"},
        ]
        self.app.start_date_entry.insert(0, "2024-05-01")
        self.app.end_date_entry.insert(0, "2024-05-31")
        filtered = self.app.get_filtered_expenses()
        self.assertEqual(len(filtered), 2)

if __name__ == "__main__":
    unittest.main()