import tkinter as tk
import sys
import subprocess

class StartMenu(tk.Toplevel):
    def __init__(self, master, kernel, callback_launch_app):
        super().__init__(master)
        self.master = master
        self.kernel = kernel
        self.callback_launch_app = callback_launch_app
        self.overrideredirect(True)
        self.configure(bg='#2d2d2d')
        self.wm_attributes("-topmost", True)

        # Позиционируем над кнопкой Пуск
        x = master.winfo_rootx() + 10
        y = master.winfo_rooty() - 450
        self.geometry(f"600x450+{x}+{y}")  # шире для двух колонок

        # ---- Основной контейнер (две колонки) ----
        main_frame = tk.Frame(self, bg='#2d2d2d')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=0, pady=0)

        # Левая колонка (кнопки)
        left_frame = tk.Frame(main_frame, bg='#2d2d2d', width=150)
        left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=5, pady=5)
        left_frame.pack_propagate(False)

        # Заголовок слева
        tk.Label(left_frame, text="VERTEX OS", font=("Segoe UI", 12, "bold"),
                 bg='#2d2d2d', fg='#00aaff').pack(anchor='w', pady=(5, 15))

        # Кнопка "Параметры" (можно открыть настройки)
        btn_settings = tk.Button(left_frame, text="⚙ Параметры", font=("Segoe UI", 10),
                                 bg='#3a3a3a', fg='white', relief=tk.FLAT,
                                 activebackground='#0078d7', activeforeground='white',
                                 anchor='w', padx=10,
                                 command=lambda: self.launch_app("параметры"))
        btn_settings.pack(fill=tk.X, pady=3)

        # Раздел "Питание" (кнопки)
        tk.Label(left_frame, text="", bg='#2d2d2d').pack(pady=5)  # разделитель

        btn_shutdown = tk.Button(left_frame, text="⏻ Выключить", font=("Segoe UI", 10),
                                 bg='#cc3333', fg='white', relief=tk.FLAT,
                                 activebackground='#ff4444', activeforeground='white',
                                 anchor='w', padx=10, command=self.shutdown)
        btn_shutdown.pack(fill=tk.X, pady=3)

        btn_restart = tk.Button(left_frame, text="⟳ Перезагрузить", font=("Segoe UI", 10),
                                bg='#33aaff', fg='white', relief=tk.FLAT,
                                activebackground='#44bbff', activeforeground='white',
                                anchor='w', padx=10, command=self.restart)
        btn_restart.pack(fill=tk.X, pady=3)

        btn_exit = tk.Button(left_frame, text="✕ Выйти из ОС", font=("Segoe UI", 10),
                             bg='#888888', fg='white', relief=tk.FLAT,
                             activebackground='#aaaaaa', activeforeground='white',
                             anchor='w', padx=10, command=self.exit_os)
        btn_exit.pack(fill=tk.X, pady=3)

        # Правая колонка (список приложений с прокруткой)
        right_frame = tk.Frame(main_frame, bg='#2d2d2d')
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Заголовок "Приложения"
        tk.Label(right_frame, text="📂 Приложения", font=("Segoe UI", 12, "bold"),
                 bg='#2d2d2d', fg='#aaaaaa').pack(anchor='w', pady=(0, 10))

        # Canvas + Scrollbar для прокрутки списка приложений
        canvas = tk.Canvas(right_frame, bg='#2d2d2d', highlightthickness=0)
        scrollbar = tk.Scrollbar(right_frame, orient="vertical", command=canvas.yview)
        apps_frame = tk.Frame(canvas, bg='#2d2d2d')

        apps_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        canvas.create_window((0, 0), window=apps_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Добавляем приложения
        apps = self.kernel.list_apps()
        if apps:
            for app in apps:
                btn = tk.Button(apps_frame, text=f"  {app}", font=("Segoe UI", 10),
                                bg='#3a3a3a', fg='white', relief=tk.FLAT,
                                activebackground='#0078d7', activeforeground='white',
                                anchor='w', padx=10,
                                command=lambda a=app: self.launch_app(a))
                btn.pack(fill=tk.X, pady=2)
        else:
            tk.Label(apps_frame, text="Нет установленных приложений",
                     bg='#2d2d2d', fg='#666').pack(pady=20)

        # Закрытие при потере фокуса
        self.bind("<FocusOut>", self.on_focus_out)
        self.focus_set()

    def launch_app(self, app_name):
        self.destroy()
        if self.callback_launch_app:
            self.callback_launch_app(app_name)

    def shutdown(self):
        self.destroy()
        sys.exit(0)

    def restart(self):
        self.destroy()
        subprocess.Popen([sys.executable, "main.py"])
        sys.exit(0)

    def exit_os(self):
        self.destroy()
        sys.exit(0)

    def on_focus_out(self, event):
        self.destroy()