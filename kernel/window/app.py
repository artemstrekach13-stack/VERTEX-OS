import tkinter as tk
from .resize import ResizeMixin

class AppWindow(tk.Frame, ResizeMixin):
    def __init__(self, parent, taskbar_frame, module, app_name, args, console=None):
        tk.Frame.__init__(self, parent, bg="#222", highlightbackground="#00aaff", highlightthickness=1)
        ResizeMixin.__init__(self)

        self.parent = parent
        self.taskbar_frame = taskbar_frame
        self.app_name = app_name
        self.console = console
        self.is_maximized = False
        self.old_geometry = (100, 100, 600, 400)
        self.taskbar_button = None

        self.place(x=100, y=100, width=600, height=400)

        # Шапка
        self.title_bar = tk.Frame(self, bg="#00aaff", height=25)
        self.title_bar.pack(fill="x")
        tk.Label(self.title_bar, text=f" {app_name.upper()} ", bg="#00aaff", fg="black", font=("Consolas", 10, "bold")).pack(side="left")
        tk.Button(self.title_bar, text=" X ", bg="#cc0000", fg="white", bd=0, command=self.close_app, font=("Consolas", 10, "bold")).pack(side="right")
        tk.Button(self.title_bar, text=" □ ", bg="#0088cc", fg="white", bd=0, command=self.toggle_maximize, font=("Consolas", 10, "bold")).pack(side="right", padx=2)
        tk.Button(self.title_bar, text=" _ ", bg="#0088cc", fg="white", bd=0, command=self.minimize, font=("Consolas", 10, "bold")).pack(side="right")

        self.content = tk.Frame(self, bg="black")
        self.content.pack(fill="both", expand=True)

        self.title_bar.bind("<Button-1>", self.start_move)
        self.title_bar.bind("<B1-Motion>", self.do_move)

        if hasattr(module, "run_gui"):
            module.run_gui(self.content, args)
        else:
            tk.Label(self.content, text=f"Приложение {app_name}", fg="white", bg="black", font=("Segoe UI", 20)).pack(expand=True)

        if self.console:
            self.console.add_window(self)
        else:
            self.create_taskbar_button()

        self.lift()

    def start_move(self, event):
        if self.is_maximized:
            return
        self.x = event.x
        self.y = event.y

    def do_move(self, event):
        if self.is_maximized:
            return
        x = self.winfo_x() + (event.x - self.x)
        y = self.winfo_y() + (event.y - self.y)
        self.place(x=x, y=y)

    def toggle_maximize(self):
        if not self.is_maximized:
            self.old_geometry = (self.winfo_x(), self.winfo_y(), self.winfo_width(), self.winfo_height())
            self.place(x=0, y=0, width=self.parent.winfo_width(), height=self.parent.winfo_height())
            self.is_maximized = True
        else:
            x, y, w, h = self.old_geometry
            self.place(x=x, y=y, width=w, height=h)
            self.is_maximized = False
        self.lift()

    def minimize(self):
        self.place_forget()

    def restore(self):
        if self.is_maximized:
            self.place(x=0, y=0, width=self.parent.winfo_width(), height=self.parent.winfo_height())
        else:
            x, y, w, h = self.old_geometry
            self.place(x=x, y=y, width=w, height=h)
        self.lift()

    def close_app(self):
        if self.taskbar_button and self.taskbar_button.winfo_exists():
            self.taskbar_button.destroy()
        if self.console:
            self.console.remove_window(self)
        self.destroy()

    def create_taskbar_button(self):
        if self.taskbar_button and self.taskbar_button.winfo_exists():
            self.taskbar_button.destroy()
        self.taskbar_button = tk.Button(
            self.taskbar_frame,
            text=f" {self.app_name.upper()} ",
            bg="#00aaff", fg="black", font=("Consolas", 9, "bold"), bd=0,
            command=self.restore_and_focus
        )
        self.taskbar_button.pack(side="left", padx=2, pady=2)

    def restore_and_focus(self):
        if not self.winfo_ismapped():
            self.restore()
        else:
            self.lift()
            self.focus_force()