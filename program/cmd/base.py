import tkinter as tk
from tkinter import scrolledtext
from .mixins.output import OutputMixin
from .mixins.history import HistoryMixin
from .mixins.input import InputMixin

class TerminalWindow(tk.Frame, OutputMixin, HistoryMixin, InputMixin):
    def __init__(self, master, kernel):
        super().__init__(master)
        self.kernel = kernel
        self.console = None
        self.history = []
        self.history_index = 0
        self.app_mode = False
        self.inline_app_mode = False

        # Поле вывода
        self.output = scrolledtext.ScrolledText(self, wrap=tk.WORD,
                                                 state='disabled',
                                                 font=("Segoe UI", 11),
                                                 bg='#0c0c0c', fg='#d4d4d4',
                                                 insertbackground='white',
                                                 relief=tk.FLAT,
                                                 highlightthickness=0,
                                                 borderwidth=0)
        self.output.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        self.output.tag_config("info", foreground="#4fc3f7")
        self.output.tag_config("success", foreground="#66ff66")
        self.output.tag_config("error", foreground="#ff5555")
        self.output.tag_config("warning", foreground="#ffaa00")
        self.output.tag_config("cmd", foreground="#ffcc66")
        self.output.tag_config("separator", foreground="#444444")

        # Строка ввода
        input_frame = tk.Frame(self, bg='#0c0c0c')
        input_frame.pack(fill=tk.X, padx=5, pady=(0, 8))
        prompt = tk.Label(input_frame, text="➜", font=("Segoe UI", 14, "bold"),
                          bg='#0c0c0c', fg='#4fc3f7')
        prompt.pack(side=tk.LEFT, padx=(0, 8))

        self.entry = tk.Entry(input_frame, font=("Segoe UI", 14),
                              bg='#1a1a1a', fg='#ffffff',
                              insertbackground='white',
                              relief=tk.FLAT,
                              highlightthickness=0,
                              borderwidth=0)
        self.entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=6)
        self.entry.bind("<Return>", self.execute_command)
        self.entry.bind("<Up>", self.history_up)
        self.entry.bind("<Down>", self.history_down)

        self.print_separator()
        self.print_info(self.kernel.get_text("welcome"))
        self.print_info(self.kernel.get_text("help_prompt"))
        self.print_separator()
        self.print_output("\n")
        self.entry.focus()