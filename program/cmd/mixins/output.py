import tkinter as tk

class OutputMixin:
    def print_output(self, text, tag=None):
        self.output.config(state='normal')
        if tag:
            self.output.insert(tk.END, text, tag)
        else:
            self.output.insert(tk.END, text)
        self.output.see(tk.END)
        self.output.config(state='disabled')

    def safe_print_output(self, text, tag=None):
        self.after(0, lambda: self.print_output(text, tag))

    def print_info(self, text):
        self.print_output(text + "\n", "info")
    def print_success(self, text):
        self.print_output(text + "\n", "success")
    def print_error(self, text):
        self.print_output(text + "\n", "error")
    def print_warning(self, text):
        self.print_output(text + "\n", "warning")
    def print_separator(self):
        self.print_output("─" * 70 + "\n", "separator")