import tkinter as tk
from tkinter import ttk, messagebox
import json
from datetime import datetime
import os

DATA_FILE = "expenses.json"

class ExpenseTracker:
    def __init__(self, root):
        self.root = root
        self.root.title("Expense Tracker — Трекер расходов")
        self.root.geometry("750x550")

        self.expenses = self.load_data()

        # ----- Блок ввода данных -----
        input_frame = ttk.LabelFrame(root, text="Добавление расхода", padding=10)
        input_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(input_frame, text="Сумма:").grid(row=0, column=0, sticky="w", padx=5, pady=2)
        self.amount_entry = ttk.Entry(input_frame, width=15)
        self.amount_entry.grid(row=0, column=1, padx=5, pady=2)

        ttk.Label(input_frame, text="Категория:").grid(row=1, column=0, sticky="w", padx=5, pady=2)
        self.category_var = tk.StringVar(value="Еда")
        categories = ["Еда", "Транспорт", "Развлечения", "Здоровье", "Другое"]
        self.category_combo = ttk.Combobox(input_frame, textvariable=self.category_var, values=categories, state="readonly")
        self.category_combo.grid(row=1, column=1, padx=5, pady=2)

        ttk.Label(input_frame, text="Дата (ГГГГ-ММ-ДД):").grid(row=2, column=0, sticky="w", padx=5, pady=2)
        self.date_entry = ttk.Entry(input_frame, width=15)
        self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d")) # Подсказка
        self.date_entry.grid(row=2, column=1, padx=5, pady=2)

        ttk.Button(input_frame, text="Добавить расход", command=self.add_expense).grid(row=3, column=0, columnspan=2, pady=10)

        # ----- Блок фильтрации -----
        filter_frame = ttk.LabelFrame(root, text="Фильтрация", padding=10)
        filter_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(filter_frame, text="Категория:").grid(row=0, column=0, padx=5, sticky="w")
        self.filter_category_var = tk.StringVar(value="Все")
        self.filter_category_combo = ttk.Combobox(filter_frame, textvariable=self.filter_category_var, values=["Все"] + categories, state="readonly")
        self.filter_category_combo.grid(row=0, column=1, padx=5)

        ttk.Label(filter_frame, text="с:").grid(row=0, column=2, padx=5)
        self.start_date_entry = ttk.Entry(filter_frame, width=10)
        self.start_date_entry.grid(row=0, column=3, padx=2)
        ttk.Label(filter_frame, text="по:").grid(row=0, column=4, padx=5)
        self.end_date_entry = ttk.Entry(filter_frame, width=10)
        self.end_date_entry.grid(row=0, column=5, padx=2)

        ttk.Button(filter_frame, text="Применить фильтр", command=self.apply_filter).grid(row=0, column=6, padx=10)

        # ----- Таблица -----
        tree_frame = ttk.Frame(root)
        tree_frame.pack(fill="both", expand=True, padx=10, pady=5)

        columns = ("amount", "category", "date")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings")

        self.tree.heading("amount", text="Сумма (руб.)")
        self.tree.heading("category", text="Категория")
        self.tree.heading("date", text="Дата")

        self.tree.column("amount", width=150, anchor="center")
        self.tree.column("category", width=200, anchor="center")
        self.tree.column("date", width=200, anchor="center")

        self.tree.pack(side="left", fill="both", expand=True)

        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")

        # ----- Итоговая сумма -----
        self.sum_label = ttk.Label(root, text="Итоговая сумма за период: 0 руб.", font=("Arial", 10, "bold"))
        self.sum_label.pack(pady=5)

        # Удаление записи
        ttk.Button(root, text="Удалить выбранный расход", command=self.delete_expense).pack(pady=5)

        self.refresh_table()
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

    # Валидация даты
    def validate_date(self, date_str):
        try:
            datetime.strptime(date_str, "%Y-%m-%d")
            return True
        except ValueError:
            return False

    def add_expense(self):
        amount = self.amount_entry.get().strip()
        category = self.category_var.get()
        date_str = self.date_entry.get().strip()

        if not amount:
            messagebox.showerror("Ошибка", "Введите сумму.")
            return
        if not date_str:
            messagebox.showerror("Ошибка", "Введите дату.")
            return

        try:
            amount = float(amount)
            if amount <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Ошибка", "Сумма должна быть положительным числом.")
            return

        if not self.validate_date(date_str):
            messagebox.showerror("Ошибка", "Неверный формат даты. Используйте ГГГГ-ММ-ДД.")
            return

        expense = {"amount": amount, "category": category, "date": date_str}
        self.expenses.append(expense)
        self.save_data()
        self.refresh_table()
        self.amount_entry.delete(0, tk.END)

        messagebox.showinfo("Успех", "Расход добавлен!")

    def delete_expense(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите запись для удаления.")
            return
        index = self.tree.index(selected[0])
        del self.expenses[index]
        self.save_data()
        self.refresh_table()

    def apply_filter(self):
        self.refresh_table()

    def get_filtered_expenses(self):
        filter_cat = self.filter_category_var.get()
        start_date = self.start_date_entry.get().strip()
        end_date = self.end_date_entry.get().strip()

        filtered = self.expenses[:]

        if filter_cat != "Все":
            filtered = [e for e in filtered if e["category"] == filter_cat]

        if start_date:
            if not self.validate_date(start_date):
                messagebox.showerror("Ошибка", "Неверный формат начальной даты.")
                return []
            filtered = [e for e in filtered if e["date"] >= start_date]

        if end_date:
            if not self.validate_date(end_date):
                messagebox.showerror("Ошибка", "Неверный формат конечной даты.")
                return []
            filtered = [e for e in filtered if e["date"] <= end_date]

        return filtered

    def refresh_table(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        filtered = self.get_filtered_expenses()
        total = 0
        for expense in filtered:
            self.tree.insert("", tk.END, values=(expense["amount"], expense["category"], expense["date"]))
            total += expense["amount"]

        self.sum_label.config(text=f"Итоговая сумма за период: {total} руб.")

    def load_data(self):
        if os.path.exists(DATA_FILE):
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        return []

    def save_data(self):
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(self.expenses, f, ensure_ascii=False, indent=4)

    def on_closing(self):
        self.save_data()
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = ExpenseTracker(root)
    root.mainloop()