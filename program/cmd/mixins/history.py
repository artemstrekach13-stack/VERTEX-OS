import tkinter as tk

class HistoryMixin:
    def history_up(self, event):
        if self.app_mode or self.inline_app_mode:
            return
        if self.history_index > 0:
            self.history_index -= 1
            self.entry.delete(0, tk.END)
            self.entry.insert(0, self.history[self.history_index])

    def history_down(self, event):
        if self.app_mode or self.inline_app_mode:
            return
        if self.history_index < len(self.history) - 1:
            self.history_index += 1
            self.entry.delete(0, tk.END)
            self.entry.insert(0, self.history[self.history_index])
        else:
            self.history_index = len(self.history)
            self.entry.delete(0, tk.END)