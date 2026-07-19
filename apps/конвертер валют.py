import tkinter as tk
from tkinter import ttk

def run_gui(parent, args):
    for w in parent.winfo_children():
        w.destroy()

    rates = {"USD": 1.0, "EUR": 0.85, "RUB": 75.0, "KZT": 450.0}
    tk.Label(parent, text="Конвертер валют", font=("Segoe UI", 14), bg='black', fg='white').pack(pady=5)

    frm = tk.Frame(parent, bg='black')
    frm.pack(pady=5)
    tk.Label(frm, text="Сумма:", bg='black', fg='white').grid(row=0, column=0, padx=5)
    amount = tk.Entry(frm, width=10, bg='#1e1e1e', fg='white')
    amount.grid(row=0, column=1, padx=5)
    tk.Label(frm, text="Из:", bg='black', fg='white').grid(row=1, column=0, padx=5)
    from_c = ttk.Combobox(frm, values=list(rates.keys()), width=8, state="readonly")
    from_c.set("USD")
    from_c.grid(row=1, column=1, padx=5)
    tk.Label(frm, text="В:", bg='black', fg='white').grid(row=2, column=0, padx=5)
    to_c = ttk.Combobox(frm, values=list(rates.keys()), width=8, state="readonly")
    to_c.set("EUR")
    to_c.grid(row=2, column=1, padx=5)

    result = tk.Label(parent, text="", bg='black', fg='#66ff66', font=("Segoe UI", 12))
    result.pack(pady=5)

    def convert():
        try:
            val = float(amount.get())
            res = val / rates[from_c.get()] * rates[to_c.get()]
            result.config(text=f"{val:.2f} {from_c.get()} = {res:.2f} {to_c.get()}")
        except:
            result.config(text="Ошибка ввода")

    tk.Button(parent, text="Конвертировать", command=convert, bg='#0078d7', fg='white', relief=tk.FLAT).pack(pady=5)