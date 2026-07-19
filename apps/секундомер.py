import tkinter as tk

def run_gui(parent, args):
    for w in parent.winfo_children():
        w.destroy()

    running = False
    sec = 0

    label = tk.Label(parent, text="00:00", font=("Segoe UI", 40), bg='black', fg='#66ff66')
    label.pack(expand=True)

    def update():
        if running:
            nonlocal sec
            sec += 1
            m, s = divmod(sec, 60)
            label.config(text=f"{m:02d}:{s:02d}")
            parent.after(1000, update)

    def start():
        nonlocal running
        if not running:
            running = True
            update()

    def stop():
        nonlocal running
        running = False

    def reset():
        nonlocal sec, running
        running = False
        sec = 0
        label.config(text="00:00")

    frm = tk.Frame(parent, bg='black')
    frm.pack(pady=10)
    tk.Button(frm, text="Старт", command=start, bg='#0078d7', fg='white', relief=tk.FLAT).pack(side='left', padx=5)
    tk.Button(frm, text="Стоп", command=stop, bg='#cc3333', fg='white', relief=tk.FLAT).pack(side='left', padx=5)
    tk.Button(frm, text="Сброс", command=reset, bg='#888', fg='white', relief=tk.FLAT).pack(side='left', padx=5)