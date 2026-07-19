import tkinter as tk
from tkinter import scrolledtext, messagebox
import os

def run_gui(parent, args):
    for w in parent.winfo_children():
        w.destroy()

    filepath = "заметки.txt"
    text = scrolledtext.ScrolledText(parent, wrap=tk.WORD, font=("Segoe UI", 12), bg='#1e1e1e', fg='white')
    text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

    if os.path.exists(filepath):
        with open(filepath, 'r', encoding='utf-8') as f:
            text.insert('1.0', f.read())

    def save():
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(text.get('1.0', tk.END))
        messagebox.showinfo("Сохранено", "Заметки сохранены")

    btn = tk.Button(parent, text="Сохранить", command=save, bg='#0078d7', fg='white', relief=tk.FLAT)
    btn.pack(pady=5)