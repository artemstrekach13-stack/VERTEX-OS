import tkinter as tk
from kernel.window import AppWindow

class InputMixin:
    def execute_command(self, event=None):
        cmd = self.entry.get().strip()
        self.entry.delete(0, tk.END)
        if not cmd:
            return

        if self.app_mode:
            if self.kernel.is_app_running():
                self.kernel.send_input_to_app(cmd)
            else:
                self.app_mode = False
                self.print_info(self.kernel.get_text("app_ended"))
                self.print_separator()
            return

        if self.inline_app_mode:
            self.print_warning(self.kernel.get_text("gui_blocked"))
            return

        self.history.append(cmd)
        self.history_index = len(self.history)
        self.print_output("➜ " + cmd + "\n", "cmd")

        result = self.kernel.execute_command(cmd)

        if result is None:
            return
        elif result == "CLEAR":
            self.clear_screen()
        elif result == "EXIT":
            self.master.quit()
        elif result.startswith("LAUNCH_APP:") or result.startswith("LAUNCH_GUI:"):
            app_name = result.split(":", 1)[1]
            self.launch_gui_app(app_name, [])
        else:
            self.print_output(result + "\n", "success")

    def clear_screen(self):
        self.output.config(state='normal')
        self.output.delete(1.0, tk.END)
        self.output.config(state='disabled')
        self.print_separator()
        self.print_info(self.kernel.get_text("clear_screen"))
        self.print_separator()

    def launch_gui_app(self, name, args):
        root = self.master.winfo_toplevel()
        console = self.console
        if console is None:
            self.print_error("Ошибка: консоль не найдена.\n")
            return

        if hasattr(console, 'taskbar_frame'):
            taskbar = console.taskbar_frame
        else:
            taskbar = tk.Frame(root, bg='#2d2d2d', height=30)
            taskbar.pack(side=tk.BOTTOM, fill=tk.X)
            taskbar.pack_propagate(False)

        try:
            module = __import__(f"apps.{name}", fromlist=["run_gui"])
        except ImportError:
            try:
                module = __import__("apps.параметры", fromlist=["run_gui"])
                name = "параметры"
            except ImportError:
                self.print_error(self.kernel.get_text("app_not_found"))
                return

        if name in ("параметры", "settings", "настройки"):
            app_window = AppWindow(root, taskbar, module, "Параметры", [console] + args, console=console)
        else:
            app_window = AppWindow(root, taskbar, module, name, args, console=console)

        self.current_app_window = app_window

        def on_window_close():
            self.current_app_window = None
            self.entry.focus()

        original_close = app_window.close_app
        def close_with_callback():
            original_close()
            on_window_close()
        app_window.close_app = close_with_callback

        app_window.bind("<Destroy>", lambda e: on_window_close())

        self.print_info(self.kernel.get_text("app_launched"))