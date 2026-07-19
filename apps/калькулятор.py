import tkinter as tk
from tkinter import font

def run_gui(parent, args):
    # Очищаем родительский фрейм
    for widget in parent.winfo_children():
        widget.destroy()

    # Делаем фон родительского фрейма чёрным (для кнопок)
    parent.configure(bg='black')

    # Переменная для хранения выражения
    expression = tk.StringVar()
    expression.set("")

    # Стиль шрифта
    btn_font = font.Font(family="Segoe UI", size=10, weight="bold")

    # Поле ввода - белый фон, чёрный текст
    entry = tk.Entry(parent, textvariable=expression, font=("Segoe UI", 16, "bold"),
                     bg='white', fg='black', insertbackground='black',
                     relief=tk.FLAT, justify='left', state='readonly',
                     highlightthickness=1, highlightcolor='gray', highlightbackground='gray')
    entry.pack(fill=tk.X, padx=10, pady=(10, 5), ipady=10)

    # Фрейм для кнопок (чёрный)
    btn_frame = tk.Frame(parent, bg='black')
    btn_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

    # Функции обработки (без изменений)
    def append_char(char):
        current = expression.get()
        if current in ("Ошибка", "Ошибка: деление на 0"):
            expression.set("")
        expression.set(current + char)

    def clear():
        expression.set("")

    def backspace():
        current = expression.get()
        if current and not current.startswith("Ошибка"):
            expression.set(current[:-1])

    def calculate():
        try:
            expr = expression.get().replace('×', '*').replace('÷', '/')
            result = eval(expr, {"__builtins__": {}}, {})
            if isinstance(result, float) and result.is_integer():
                result = int(result)
            expression.set(str(result))
        except ZeroDivisionError:
            expression.set("Ошибка: деление на 0")
        except Exception:
            expression.set("Ошибка")

    def key_press(event):
        key = event.char
        if key in '0123456789+-*/.%':
            append_char(key)
        elif key == '\r':  # Enter
            calculate()
        elif key == '\x08':  # Backspace
            backspace()
        elif key.upper() == 'C':
            clear()

    parent.bind('<Key>', key_press)
    parent.focus_set()

    # Кнопки (без изменений, тёмные)
    buttons = [
        ('C', 0, 0, 1), ('⌫', 0, 1, 1), ('%', 0, 2, 1), ('÷', 0, 3, 1),
        ('7', 1, 0, 1), ('8', 1, 1, 1), ('9', 1, 2, 1), ('×', 1, 3, 1),
        ('4', 2, 0, 1), ('5', 2, 1, 1), ('6', 2, 2, 1), ('-', 2, 3, 1),
        ('1', 3, 0, 1), ('2', 3, 1, 1), ('3', 3, 2, 1), ('+', 3, 3, 1),
        ('0', 4, 0, 2), ('.', 4, 2, 1), ('=', 4, 3, 1)
    ]

    for (text, row, col, span) in buttons:
        cmd = None
        if text == 'C':
            cmd = clear
        elif text == '⌫':
            cmd = backspace
        elif text == '=':
            cmd = calculate
        elif text in ('+', '-', '×', '÷', '%'):
            cmd = lambda t=text: append_char(' ' + t + ' ') if t != '%' else append_char('%')
        elif text == '.':
            cmd = lambda: append_char('.')
        else:
            cmd = lambda t=text: append_char(t)

        # Цвета кнопок
        if text == '=':
            bg_color = '#005f9e'
            fg_color = 'white'
        elif text in ('C', '⌫'):
            bg_color = '#8b0000'
            fg_color = 'white'
        elif text in ('+', '-', '×', '÷', '%'):
            bg_color = '#2d2d2d'
            fg_color = '#cccccc'
        else:
            bg_color = '#1e1e1e'
            fg_color = 'white'

        btn = tk.Button(btn_frame, text=text, font=btn_font,
                        bg=bg_color, fg=fg_color, relief=tk.FLAT,
                        command=cmd, activebackground='#444444', activeforeground='white')
        btn.grid(row=row, column=col, columnspan=span, sticky='nsew', padx=2, pady=2)

    # Настройка растягивания
    for i in range(5):
        btn_frame.rowconfigure(i, weight=1)
    for j in range(4):
        btn_frame.columnconfigure(j, weight=1)