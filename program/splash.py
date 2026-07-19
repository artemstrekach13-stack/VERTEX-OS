import tkinter as tk
from tkinter import ttk
import os
from PIL import Image, ImageTk

class SplashScreen:
    def __init__(self, master, logo_path=None, callback=None, kernel=None):
        self.master = master
        self.callback = callback
        self.kernel = kernel

        self.splash_frame = tk.Frame(master, bg='black')
        self.splash_frame.pack(fill=tk.BOTH, expand=True)

        self.logo_label = tk.Label(self.splash_frame, bg='black')
        self.logo_label.place(relx=0.5, rely=0.4, anchor='center')

        if logo_path and os.path.exists(logo_path):
            self.load_logo(logo_path)

        style = ttk.Style()
        style.theme_use('clam')
        style.configure("TProgressbar",
                        background='white',
                        troughcolor='gray',
                        bordercolor='black',
                        lightcolor='gray',
                        darkcolor='gray')

        self.progress = ttk.Progressbar(self.splash_frame, length=400, mode='determinate',
                                        style="TProgressbar")
        self.progress.place(relx=0.5, rely=0.82, anchor='center')

        self.percent_label = tk.Label(self.splash_frame, text="0%", font=("Segoe UI", 16, "bold"),
                                      fg='white', bg='black')
        self.percent_label.place(relx=0.5, rely=0.88, anchor='center')

        self.master.update()

    def load_logo(self, logo_path):
        try:
            img = Image.open(logo_path)
            self.master.update_idletasks()
            sw = self.master.winfo_width()
            sh = self.master.winfo_height()
            max_w = int(sw * 0.6) if sw > 0 else 400
            max_h = int(sh * 0.5) if sh > 0 else 300
            img.thumbnail((max_w, max_h), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(img)
            self.logo_label.config(image=photo)
            self.logo_label.image = photo
        except Exception as e:
            print(f"Ошибка загрузки логотипа: {e}")

    def update_progress(self, percent):
        self.progress['value'] = percent
        self.percent_label.config(text=f"{percent}%")
        self.master.update()

    def finish(self):
        self.splash_frame.destroy()
        if self.callback:
            self.callback(self.master, self.kernel)