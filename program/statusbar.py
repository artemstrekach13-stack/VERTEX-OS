import tkinter as tk
import time
import json
import os

class StatusBar(tk.Frame):
    def __init__(self, master, kernel, console_interface):
        super().__init__(master)
        self.kernel = kernel
        self.console = console_interface
        self.configure(bg='#2d2d2d', height=36)
        self.pack_propagate(False)

        # Доступные раскладки (языки интерфейса)
        self.layouts = ['RU', 'EN', 'DE', 'FR']
        # Текущая раскладка из настроек (по умолчанию RU)
        self.current_layout = self.kernel.settings.get('language', 'RU').upper()

        # Левая часть: Пуск
        left_frame = tk.Frame(self, bg='#2d2d2d')
        left_frame.pack(side=tk.LEFT, fill=tk.X, expand=True)

        self.start_btn = tk.Button(left_frame, text="◀ Пуск", font=("Segoe UI", 10, "bold"),
                                   bg='#0078d7', fg='white', relief=tk.FLAT,
                                   activebackground='#1a8cff', activeforeground='white',
                                   command=self.toggle_menu)
        self.start_btn.pack(side=tk.LEFT, padx=(2, 5), pady=2)

        # Панель задач
        self.taskbar_frame = tk.Frame(left_frame, bg='#2d2d2d')
        self.taskbar_frame.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)

        # Правая часть: язык и время
        right_frame = tk.Frame(self, bg='#2d2d2d')
        right_frame.pack(side=tk.RIGHT, fill=tk.Y)

        # Кликабельная раскладка
        self.layout_label = tk.Label(right_frame, text=f"⌨️ {self.current_layout}",
                                     font=("Segoe UI", 10), fg='#aaaaaa', bg='#2d2d2d',
                                     cursor='hand2')
        self.layout_label.pack(side=tk.LEFT, padx=5, pady=5)
        self.layout_label.bind("<Button-1>", self.cycle_layout)

        # Время
        self.time_label = tk.Label(right_frame, font=("Segoe UI", 10),
                                   fg='#66ff66', bg='#2d2d2d')
        self.time_label.pack(side=tk.LEFT, padx=5, pady=5)

        self.update_time()
        self.start_menu = None

    def toggle_menu(self):
        if self.start_menu and self.start_menu.winfo_exists():
            self.start_menu.destroy()
            self.start_menu = None
        else:
            from .menu_ui import StartMenu   # если у тебя menu_ui в program/ind/
            # Если menu_ui.py лежит прямо в program/, то просто from .menu_ui import StartMenu
            self.start_menu = StartMenu(self.start_btn, self.console.menu_engine)

    def update_time(self):
        current_time = time.strftime("%H:%M:%S")
        self.time_label.config(text=f"⏱ {current_time}")
        self.after(1000, self.update_time)

    def update_layout_volume(self, settings):
        """Обновляет отображение раскладки при загрузке настроек."""
        layout = settings.get('language', 'RU').upper()
        self.current_layout = layout
        self.layout_label.config(text=f"⌨️ {layout}")

    def cycle_layout(self, event=None):
        """Переключает раскладку по кругу при клике."""
        try:
            idx = self.layouts.index(self.current_layout)
        except ValueError:
            idx = 0
        next_idx = (idx + 1) % len(self.layouts)
        new_lang = self.layouts[next_idx].lower()  # 'ru', 'en', 'de', 'fr'
        self.current_layout = self.layouts[next_idx]

        # Обновляем отображение
        self.layout_label.config(text=f"⌨️ {self.current_layout}")

        # Сохраняем в настройки
        self.kernel.settings['language'] = new_lang
        self.kernel.save_settings(self.kernel.settings)

        # Перезагружаем язык в ядре
        self.kernel.reload_language(new_lang)

        # Применяем настройки ко всему интерфейсу (обновляет текст)
        self.console.apply_settings(self.kernel.settings)