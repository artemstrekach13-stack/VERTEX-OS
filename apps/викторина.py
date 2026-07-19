import tkinter as tk
from tkinter import messagebox

def run_gui(parent, args):
    for w in parent.winfo_children():
        w.destroy()

    questions = [
        ("Столица России?", ["Москва", "СПб", "Киев", "Минск"], 0),
        ("2+2?", ["3", "4", "5", "6"], 1),
        ("Самый большой океан?", ["Атлантический", "Тихий", "Индийский", "Северный"], 1)
    ]
    q_idx = 0
    score = 0

    q_label = tk.Label(parent, text="", font=("Segoe UI", 14), bg='black', fg='white')
    q_label.pack(pady=10)
    vars_ = []
    for i in range(4):
        var = tk.IntVar(value=0)
        rb = tk.Radiobutton(parent, text="", variable=var, value=i+1, bg='black', fg='white', selectcolor='black')
        rb.pack(anchor='w', padx=20)
        vars_.append((rb, var))

    def show_q():
        nonlocal q_idx
        if q_idx >= len(questions):
            messagebox.showinfo("Викторина окончена", f"Ваш результат: {score}/{len(questions)}")
            return
        q, opts, _ = questions[q_idx]
        q_label.config(text=q)
        for i, (rb, var) in enumerate(vars_):
            rb.config(text=opts[i])
            var.set(0)

    def next_q():
        nonlocal q_idx, score
        selected = -1
        for i, (rb, var) in enumerate(vars_):
            if var.get() == i+1:
                selected = i
                break
        if selected == -1:
            messagebox.showwarning("Выберите ответ")
            return
        if selected == questions[q_idx][2]:
            score += 1
        q_idx += 1
        show_q()

    show_q()
    tk.Button(parent, text="Далее", command=next_q, bg='#0078d7', fg='white', relief=tk.FLAT).pack(pady=10)