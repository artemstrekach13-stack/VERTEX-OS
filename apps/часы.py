import tkinter as tk
import time

def run_gui(parent, args):
    for w in parent.winfo_children():
        w.destroy()

    label = tk.Label(parent, font=("Segoe UI", 48), bg='black', fg='#00ff88')
    label.pack(expand=True)

    def update():
        label.config(text=time.strftime("%H:%M:%S"))
        parent.after(1000, update)
    update()