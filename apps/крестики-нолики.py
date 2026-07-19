import tkinter as tk
from tkinter import messagebox

def run_gui(parent, args):
    for w in parent.winfo_children():
        w.destroy()

    board = [""] * 9
    turn = "X"
    btns = []

    def check_win():
        win = [(0,1,2),(3,4,5),(6,7,8),(0,3,6),(1,4,7),(2,5,8),(0,4,8),(2,4,6)]
        for a,b,c in win:
            if board[a] == board[b] == board[c] and board[a]:
                return board[a]
        if "" not in board:
            return "Ничья"
        return None

    def click(i):
        nonlocal turn
        if board[i] or check_win():
            return
        board[i] = turn
        btns[i].config(text=turn, state="disabled")
        winner = check_win()
        if winner:
            messagebox.showinfo("Игра окончена", f"Победил: {winner}" if winner != "Ничья" else "Ничья")
            parent.after(500, restart)
        else:
            turn = "O" if turn == "X" else "X"

    def restart():
        nonlocal turn, board
        board = [""] * 9
        turn = "X"
        for btn in btns:
            btn.config(text="", state="normal")

    frm = tk.Frame(parent)
    frm.pack(expand=True)
    for i in range(9):
        btn = tk.Button(frm, text="", font=("Segoe UI", 20), width=5, height=2,
                        bg='#2d2d2d', fg='white', relief=tk.FLAT,
                        command=lambda i=i: click(i))
        btn.grid(row=i//3, column=i%3, padx=2, pady=2)
        btns.append(btn)
    tk.Button(parent, text="Новая игра", command=restart, bg='#0078d7', fg='white', relief=tk.FLAT).pack(pady=5)