import tkinter as tk
from tkinter import ttk, messagebox
import requests
import json
import os
from datetime import datetime

API_URL = "https://api.exchangerate-api.com/v4/latest/"

class CurrencyConverter:
    def __init__(self, root):
        self.root = root
        self.root.title("Currency Converter")
        self.root.geometry("700x500")
        self.root.resizable(False, False)

        self.currencies = []
        self.exchange_rates = {}
        self.history_file = "history.json"
        self.history = self.load_history()

        self.fetch_currencies()
        self.create_widgets()
        self.update_history_table()

    def fetch_currencies(self):
        """Получение списка валют через API"""
        try:
            response = requests.get(API_URL + "USD")
            data = response.json()
            self.currencies = sorted(data['rates'].keys())
            self.exchange_rates = data['rates']
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить валюты: {e}")
            self.currencies = ["USD", "EUR", "RUB", "KZT", "GBP", "JPY", "CNY"]

    def create_widgets(self):
        # Фрейм для ввода
        input_frame = ttk.LabelFrame(self.root, text="Конвертация", padding=10)
        input_frame.pack(fill="x", padx=10, pady=10)

        # Сумма
        ttk.Label(input_frame, text="Сумма:").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.amount_entry = ttk.Entry(input_frame, width=20)
        self.amount_entry.grid(row=0, column=1, padx=5, pady=5)

        # Из валюты
        ttk.Label(input_frame, text="Из валюты:").grid(row=1, column=0, sticky="w", padx=5, pady=5)
        self.from_currency = ttk.Combobox(input_frame, values=self.currencies, width=17)
        self.from_currency.grid(row=1, column=1, padx=5, pady=5)
        self.from_currency.set("USD")

        # В валюту
        ttk.Label(input_frame, text="В валюту:").grid(row=2, column=0, sticky="w", padx=5, pady=5)
        self.to_currency = ttk.Combobox(input_frame, values=self.currencies, width=17)
        self.to_currency.grid(row=2, column=1, padx=5, pady=5)
        self.to_currency.set("EUR")

        # Кнопка конвертации
        self.convert_btn = ttk.Button(input_frame, text="Конвертировать", command=self.convert)
        self.convert_btn.grid(row=3, column=0, columnspan=2, pady=10)

        # Результат
        self.result_label = ttk.Label(input_frame, text="Результат: --", font=("Arial", 12, "bold"))
        self.result_label.grid(row=4, column=0, columnspan=2, pady=5)

        # Фрейм для истории
        history_frame = ttk.LabelFrame(self.root, text="История конвертаций", padding=10)
        history_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Таблица истории
        columns = ("Дата", "Сумма", "Из", "В", "Результат", "Курс")
        self.history_tree = ttk.Treeview(history_frame, columns=columns, show="headings", height=12)

        for col in columns:
            self.history_tree.heading(col, text=col)
            self.history_tree.column(col, width=100)

        scrollbar = ttk.Scrollbar(history_frame, orient="vertical", command=self.history_tree.yview)
        self.history_tree.configure(yscrollcommand=scrollbar.set)

        self.history_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Кнопки управления историей
        btn_frame = ttk.Frame(self.root)
        btn_frame.pack(fill="x", padx=10, pady=(0, 10))

        ttk.Button(btn_frame, text="Очистить историю", command=self.clear_history).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Обновить курсы", command=self.refresh_rates).pack(side="left", padx=5)

    def get_exchange_rate(self, from_curr, to_curr):
        """Получение курса через API"""
        try:
            # Если уже есть курс для from_curr
            if from_curr not in self.exchange_rates or self.exchange_rates.get("base") != from_curr:
                response = requests.get(API_URL + from_curr)
                data = response.json()
                self.exchange_rates = data['rates']
                self.exchange_rates["base"] = from_curr
            return self.exchange_rates.get(to_curr, None)
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось получить курс: {e}")
            return None

    def convert(self):
        """Конвертация и сохранение в историю"""
        try:
            amount = float(self.amount_entry.get())
            if amount <= 0:
                messagebox.showwarning("Ошибка", "Сумма должна быть положительным числом!")
                return
        except ValueError:
            messagebox.showwarning("Ошибка", "Введите корректное число!")
            return

        from_curr = self.from_currency.get()
        to_curr = self.to_currency.get()

        if not from_curr or not to_curr:
            messagebox.showwarning("Ошибка", "Выберите валюты!")
            return

        rate = self.get_exchange_rate(from_curr, to_curr)
        if rate is None:
            messagebox.showerror("Ошибка", "Не удалось получить курс валюты")
            return

        converted_amount = amount * rate
        result_text = f"{converted_amount:.2f} {to_curr}"
        self.result_label.config(text=f"Результат: {result_text}")

        # Сохраняем в историю
        history_entry = {
            "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "amount": amount,
            "from_currency": from_curr,
            "to_currency": to_curr,
            "result": round(converted_amount, 2),
            "rate": round(rate, 4)
        }
        self.history.append(history_entry)
        self.save_history()
        self.update_history_table()

    def load_history(self):
        """Загрузка истории из JSON"""
        if os.path.exists(self.history_file):
            try:
                with open(self.history_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            except:
                return []
        return []

    def save_history(self):
        """Сохранение истории в JSON"""
        with open(self.history_file, "w", encoding="utf-8") as f:
            json.dump(self.history, f, indent=4, ensure_ascii=False)

    def update_history_table(self):
        """Обновление отображения истории"""
        for row in self.history_tree.get_children():
            self.history_tree.delete(row)

        for entry in reversed(self.history[-20:]):  # Показываем последние 20 записей
            self.history_tree.insert("", "end", values=(
                entry["date"],
                f"{entry['amount']} {entry['from_currency']}",
                entry["from_currency"],
                entry["to_currency"],
                f"{entry['result']} {entry['to_currency']}",
                entry["rate"]
            ))

    def clear_history(self):
        """Очистка истории"""
        self.history = []
        self.save_history()
        self.update_history_table()
        messagebox.showinfo("Информация", "История очищена")

    def refresh_rates(self):
        """Обновление курсов валют"""
        self.fetch_currencies()
        self.from_currency['values'] = self.currencies
        self.to_currency['values'] = self.currencies
        messagebox.showinfo("Информация", "Список валют обновлён")

if __name__ == "__main__":
    root = tk.Tk()
    app = CurrencyConverter(root)
    root.mainloop()