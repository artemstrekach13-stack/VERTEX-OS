import tkinter as tk

def run_gui(parent, args):
    for w in parent.winfo_children():
        w.destroy()

    data = {"hello": "привет", "world": "мир", "good": "хороший", "bad": "плохой"}
    tk.Label(parent, text="Словарь (англ->рус)", bg='black', fg='white', font=("Segoe UI", 12)).pack(pady=5)
    entry = tk.Entry(parent, bg='#1e1e1e', fg='white')
    entry.pack(pady=5)
    res = tk.Label(parent, text="", bg='black', fg='#66ff66', font=("Segoe UI", 14))
    res.pack(pady=5)

    def translate():
        word = entry.get().strip().lower()
        res.config(text=data.get(word, "Не найдено"))
    tk.Button(parent, text="Перевести", command=translate, bg='#0078d7', fg='white', relief=tk.FLAT).pack(pady=5)