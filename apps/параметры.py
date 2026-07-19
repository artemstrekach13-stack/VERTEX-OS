import tkinter as tk
from tkinter import ttk, colorchooser, messagebox
import json
import os

SETTINGS_PATH = "kernel/settings.json"

def load_settings():
    if os.path.exists(SETTINGS_PATH):
        with open(SETTINGS_PATH, 'r') as f:
            return json.load(f)
    return {}

def save_settings(settings):
    with open(SETTINGS_PATH, 'w') as f:
        json.dump(settings, f, indent=4)

def run_gui(parent, args):
    # args[0] — это console (объект ConsoleInterface)
    console = args[0] if args else None
    kernel = console.kernel if console and hasattr(console, 'kernel') else None

    def rebuild_ui():
        for widget in parent.winfo_children():
            widget.destroy()

        if not kernel:
            # Если ядро недоступно, показываем заглушку
            tk.Label(parent, text="Ошибка: ядро не найдено", bg='black', fg='red', font=("Segoe UI", 14)).pack(expand=True)
            return

        settings = load_settings()

        tk.Label(parent, text=kernel.get_text("settings_title"), font=("Segoe UI", 18, "bold"),
                 bg='black', fg='white').pack(pady=10)

        frame = tk.Frame(parent, bg='black')
        frame.pack(pady=10, padx=20, fill='both', expand=True)

        # Фон
        tk.Label(frame, text=kernel.get_text("settings_bg"), bg='black', fg='white', font=("Segoe UI", 11)).grid(row=0, column=0, sticky='w', pady=5)
        bg_color_var = tk.StringVar(value=settings.get('background_color', '#1e1e1e'))
        bg_entry = tk.Entry(frame, textvariable=bg_color_var, width=20, bg='#1a1a1a', fg='white', insertbackground='white', relief=tk.FLAT)
        bg_entry.grid(row=0, column=1, padx=10, pady=5)
        def choose_color():
            color = colorchooser.askcolor(title=kernel.get_text("choose_color"))[1]
            if color:
                bg_color_var.set(color)
        tk.Button(frame, text=kernel.get_text("choose_color"), command=choose_color, bg='#2d2d2d', fg='white', relief=tk.FLAT).grid(row=0, column=2, padx=5)

        # Яркость
        tk.Label(frame, text=kernel.get_text("settings_brightness"), bg='black', fg='white', font=("Segoe UI", 11)).grid(row=1, column=0, sticky='w', pady=5)
        brightness_var = tk.DoubleVar(value=settings.get('brightness', 1.0))
        brightness_scale = ttk.Scale(frame, from_=0.3, to=1.0, variable=brightness_var, length=200)
        brightness_scale.grid(row=1, column=1, padx=10, pady=5)
        brightness_label = tk.Label(frame, text=f"{int(brightness_var.get()*100)}%", bg='black', fg='white')
        brightness_label.grid(row=1, column=2, padx=5)
        def update_brightness_label(*args):
            brightness_label.config(text=f"{int(brightness_var.get()*100)}%")
        brightness_var.trace('w', update_brightness_label)

        # Громкость
        tk.Label(frame, text=kernel.get_text("settings_volume"), bg='black', fg='white', font=("Segoe UI", 11)).grid(row=2, column=0, sticky='w', pady=5)
        volume_var = tk.DoubleVar(value=settings.get('volume', 0.8))
        volume_scale = ttk.Scale(frame, from_=0.0, to=1.0, variable=volume_var, length=200)
        volume_scale.grid(row=2, column=1, padx=10, pady=5)
        volume_label = tk.Label(frame, text=f"{int(volume_var.get()*100)}%", bg='black', fg='white')
        volume_label.grid(row=2, column=2, padx=5)
        def update_volume_label(*args):
            volume_label.config(text=f"{int(volume_var.get()*100)}%")
        volume_var.trace('w', update_volume_label)

        # Раскладка
        tk.Label(frame, text=kernel.get_text("settings_layout"), bg='black', fg='white', font=("Segoe UI", 11)).grid(row=3, column=0, sticky='w', pady=5)
        layout_var = tk.StringVar(value=settings.get('keyboard_layout', 'RU'))
        layout_combo = ttk.Combobox(frame, textvariable=layout_var, values=['RU', 'EN', 'DE', 'FR'], state='readonly', width=10)
        layout_combo.grid(row=3, column=1, padx=10, pady=5)

        # Язык
        tk.Label(frame, text=kernel.get_text("settings_language"), bg='black', fg='white', font=("Segoe UI", 11)).grid(row=4, column=0, sticky='w', pady=5)
        lang_var = tk.StringVar(value=settings.get('language', 'ru'))
        lang_combo = ttk.Combobox(frame, textvariable=lang_var, values=['ru', 'en'], state='readonly', width=10)
        lang_combo.grid(row=4, column=1, padx=10, pady=5)

        # Панель задач
        tk.Label(frame, text=kernel.get_text("settings_taskbar"), bg='black', fg='white', font=("Segoe UI", 11)).grid(row=5, column=0, sticky='w', pady=5)
        taskbar_var = tk.StringVar(value=settings.get('taskbar_position', 'bottom'))
        taskbar_combo = ttk.Combobox(frame, textvariable=taskbar_var, values=['bottom', 'top', 'left', 'right'], state='readonly', width=10)
        taskbar_combo.grid(row=5, column=1, padx=10, pady=5)

        # Кнопки
        btn_frame = tk.Frame(frame, bg='black')
        btn_frame.grid(row=6, column=0, columnspan=3, pady=20)

        def apply_settings():
            new_settings = {
                'background_color': bg_color_var.get(),
                'brightness': brightness_var.get(),
                'volume': volume_var.get(),
                'keyboard_layout': layout_var.get(),
                'language': lang_var.get(),
                'taskbar_position': taskbar_var.get()
            }
            save_settings(new_settings)

            if kernel:
                kernel.reload_language(lang_var.get())

            if console:
                console.apply_settings(new_settings)

            rebuild_ui()
            messagebox.showinfo(kernel.get_text("settings_saved"), kernel.get_text("settings_saved"))

        tk.Button(btn_frame, text=kernel.get_text("settings_apply"), command=apply_settings, bg='#00aaff', fg='black', relief=tk.FLAT, width=15).pack(side=tk.LEFT, padx=5)

        def close_app():
            parent.master.destroy()

        tk.Button(btn_frame, text=kernel.get_text("settings_close"), command=close_app, bg='#cc0000', fg='white', relief=tk.FLAT, width=15).pack(side=tk.LEFT, padx=5)

        # Информация
        tk.Label(frame, text=kernel.get_text("settings_info"),
                 bg='black', fg='gray', font=("Segoe UI", 9)).grid(row=7, column=0, columnspan=3, pady=5)
        tk.Label(frame, text=kernel.get_text("settings_lang_restart"),
                 bg='black', fg='gray', font=("Segoe UI", 9)).grid(row=8, column=0, columnspan=3, pady=2)

        update_brightness_label()
        update_volume_label()

    rebuild_ui()