import tkinter as tk

def run_gui(parent, args):
    for w in parent.winfo_children():
        w.destroy()

    sec = 60
    running = False

    entry = tk.Entry(parent, width=5, font=("Segoe UI", 16), bg='#1e1e1e', fg='white')
    entry.insert(0, "60")
    entry.pack(pady=5)

    label = tk.Label(parent, text="60", font=("Segoe UI", 36), bg='black', fg='#66ff66')
    label.pack(expand=True)

    def update():
        nonlocal sec
        if running and sec > 0:
            sec -= 1
            label.config(text=str(sec))
            parent.after(1000, update)
        elif sec == 0:
            label.config(text="Время!")
            running = False

    def start():
        nonlocal sec, running
        try:
            sec = int(entry.get())
            if sec <= 0:
                raise ValueError
        except:
            sec = 10
        label.config(text=str(sec))
        running = True
        update()

    def stop():
        nonlocal running
        running = False

    frm = tk.Frame(parent, bg='black')
    frm.pack(pady=5)
    tk.Button(frm, text="Старт", command=start, bg='#0078d7', fg='white', relief=tk.FLAT).pack(side='left', padx=5)
    tk.Button(frm, text="Стоп", command=stop, bg='#cc3333', fg='white', relief=tk.FLAT).pack(side='left', padx=5)