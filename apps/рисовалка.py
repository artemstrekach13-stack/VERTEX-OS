import tkinter as tk

def run_gui(parent, args):
    for w in parent.winfo_children():
        w.destroy()

    canvas = tk.Canvas(parent, bg='white', width=400, height=300)
    canvas.pack(expand=True, fill=tk.BOTH, padx=10, pady=10)

    last_x, last_y = None, None

    def start(event):
        nonlocal last_x, last_y
        last_x, last_y = event.x, event.y

    def draw(event):
        nonlocal last_x, last_y
        if last_x and last_y:
            canvas.create_line(last_x, last_y, event.x, event.y, width=3, fill='black')
            last_x, last_y = event.x, event.y

    canvas.bind("<Button-1>", start)
    canvas.bind("<B1-Motion>", draw)

    def clear_canvas():
        canvas.delete("all")
    tk.Button(parent, text="Очистить", command=clear_canvas, bg='#cc3333', fg='white', relief=tk.FLAT).pack(pady=5)