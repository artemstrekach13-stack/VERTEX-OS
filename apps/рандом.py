import tkinter as tk
import random

def run_gui(parent, args):
    for w in parent.winfo_children():
        w.destroy()

    tk.Label(parent, text="Случайное число от 1 до 100", bg='black', fg='white', font=("Segoe UI", 12)).pack(pady=5)
    res = tk.Label(parent, text="", font=("Segoe UI", 24), bg='black', fg='#66ff66')
    res.pack(pady=10)

    def generate():
        res.config(text=str(random.randint(1, 100)))
    tk.Button(parent, text="Сгенерировать", command=generate, bg='#0078d7', fg='white', relief=tk.FLAT).pack(pady=5)