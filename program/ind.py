import tkinter as tk
from .cmd import TerminalWindow
from .menu import StartMenu
import os
import json
import time
from PIL import Image, ImageTk

class ConsoleInterface(tk.Frame):
    def __init__(self, master, kernel):
        super().__init__(master)
        self.master = master
        self.kernel = kernel
        self.configure(bg='#1e1e1e')

        self.settings = self.load_settings()
        self.open_windows = []
        self.start_menu = None

        # ---- Верхняя панель ----
        top_frame = tk.Frame(self, bg='#2d2d2d', height=40)
        top_frame.pack(fill=tk.X, side=tk.TOP)
        top_frame.pack_propagate(False)

        logo_path = "kernel/logo/logo.png"
        if os.path.exists(logo_path):
            try:
                img = Image.open(logo_path)
                img.thumbnail((80, 32), Image.Resampling.LANCZOS)
                self.logo_img = ImageTk.PhotoImage(img)
                logo_label = tk.Label(top_frame, image=self.logo_img, bg='#2d2d2d')
                logo_label.pack(side=tk.LEFT, padx=(10, 5), pady=2)
            except:
                pass

        title = tk.Label(top_frame, text="VERTEX OS",
                         font=("Segoe UI", 13, "bold"), fg='#cccccc', bg='#2d2d2d')
        title.pack(side=tk.LEFT, padx=15, pady=5)

        status_dot = tk.Label(top_frame, text="●", font=("Segoe UI", 10),
                              fg='#66ff66', bg='#2d2d2d')
        status_dot.pack(side=tk.RIGHT, padx=10, pady=5)

        # ---- Основной контейнер ----
        self.main_container = tk.Frame(self, bg='#1e1e1e')
        self.main_container.pack(fill=tk.BOTH, expand=True, padx=8, pady=(0,0))

        self.app_container = tk.Frame(self.main_container, bg='#1e1e1e')
        self.app_container.pack(fill=tk.BOTH, expand=True)
        self.app_container.pack_forget()

        self.terminal_container = tk.Frame(self.main_container, bg='#1e1e1e')
        self.terminal_container.pack(fill=tk.BOTH, expand=True)
        self.terminal = TerminalWindow(self.terminal_container, kernel)
        self.terminal.pack(fill=tk.BOTH, expand=True)
        self.terminal.console = self

        # ---- Нижняя панель ----
        self.bottom_panel = tk.Frame(self, bg='#2d2d2d', height=36)
        self.bottom_panel.pack(fill=tk.X, side=tk.BOTTOM)
        self.bottom_panel.pack_propagate(False)

        left_frame = tk.Frame(self.bottom_panel, bg='#2d2d2d')
        left_frame.pack(side=tk.LEFT, fill=tk.X, expand=True)

        self.start_btn = tk.Button(left_frame, text="◀ Пуск", font=("Segoe UI", 10, "bold"),
                                   bg='#0078d7', fg='white', relief=tk.FLAT,
                                   activebackground='#1a8cff', activeforeground='white',
                                   command=self.toggle_menu)
        self.start_btn.pack(side=tk.LEFT, padx=(2, 5), pady=2)

        self.taskbar_frame = tk.Frame(left_frame, bg='#2d2d2d')
        self.taskbar_frame.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)

        right_frame = tk.Frame(self.bottom_panel, bg='#2d2d2d')
        right_frame.pack(side=tk.RIGHT, fill=tk.Y)

        # Метка для отображения раскладки
        self.layout_label = tk.Label(right_frame, text="⌨️ RU",
                                     font=("Segoe UI", 10), fg='#aaaaaa', bg='#2d2d2d')
        self.layout_label.pack(side=tk.LEFT, padx=5, pady=5)

        # Метка для времени
        self.time_label = tk.Label(right_frame, font=("Segoe UI", 10),
                                   fg='#66ff66', bg='#2d2d2d')
        self.time_label.pack(side=tk.LEFT, padx=5, pady=5)

        self.update_time()
        self.apply_settings(self.settings)

    # ---------- Обновление времени и раскладки ----------
    def update_time(self):
        current_time = time.strftime("%H:%M:%S")
        self.time_label.config(text=f"⏱ {current_time}")

        # Получаем текущую раскладку из ядра
        layout = self.kernel.get_current_layout()
        self.layout_label.config(text=f"⌨️ {layout}")

        self.after(1000, self.update_time)

    # ---------- Остальные методы ----------
    def toggle_menu(self):
        if self.start_menu and self.start_menu.winfo_exists():
            self.start_menu.destroy()
            self.start_menu = None
        else:
            self.start_menu = StartMenu(self.start_btn, self.kernel, self.launch_app_from_menu)

    def launch_app_from_menu(self, app_name):
        self.terminal.launch_gui_app(app_name, [])

    def load_settings(self):
        path = "kernel/settings.json"
        if os.path.exists(path):
            with open(path, 'r') as f:
                return json.load(f)
        return {}

    def apply_settings(self, settings):
        bg = settings.get('background_color', '#1e1e1e')
        self.configure(bg=bg)
        if hasattr(self, 'main_container'):
            self.main_container.configure(bg=bg)
        if hasattr(self, 'terminal_container'):
            self.terminal_container.configure(bg=bg)
        if hasattr(self, 'app_container'):
            self.app_container.configure(bg=bg)

        if hasattr(self, 'kernel'):
            lang = settings.get('language', 'ru')
            self.kernel.reload_language(lang)

        # Обновляем раскладку в панели
        layout = self.kernel.get_current_layout()
        self.layout_label.config(text=f"⌨️ {layout}")

    def add_window(self, window):
        if window not in self.open_windows:
            self.open_windows.append(window)
            self.update_taskbar_buttons()

    def remove_window(self, window):
        if window in self.open_windows:
            self.open_windows.remove(window)
            self.update_taskbar_buttons()

    def update_taskbar_buttons(self):
        for child in self.taskbar_frame.winfo_children():
            child.destroy()
        for win in self.open_windows:
            win.create_taskbar_button()

    def show_app(self):
        self.terminal_container.pack_forget()
        self.app_container.pack(fill=tk.BOTH, expand=True)

    def hide_app(self):
        self.app_container.pack_forget()
        self.terminal_container.pack(fill=tk.BOTH, expand=True)
        for widget in self.app_container.winfo_children():
            widget.destroy()