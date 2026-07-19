import os
import sys
import json
import subprocess
import threading
import time
import inspect

class Kernel:
    def __init__(self):
        self.system_name = "VERTEX OS"
        self.version = "1.0"
        self.apps_dir = "apps"
        self.available_apps = self.scan_apps()
        self.inline_apps = []
        self.current_process = None
        self.process_stdin = None
        self.root_dir = os.path.abspath(os.getcwd())

        self.settings = self.load_settings()
        self.language_code = self.settings.get('language', 'ru')
        self.translations = self.load_language(self.language_code)

    # ---------- ЗАЩИТА ----------
    def _is_call_allowed(self):
        root = os.path.abspath(self.root_dir)
        frame = inspect.currentframe().f_back.f_back
        caller_path = os.path.abspath(frame.f_code.co_filename)
        return caller_path.startswith(root)

    # ---------- НАСТРОЙКИ ----------
    def load_settings(self):
        path = "kernel/settings.json"
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {}

    def save_settings(self, settings_dict):
        if not self._is_call_allowed():
            raise PermissionError("Доступ запрещён")
        path = "kernel/settings.json"
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(settings_dict, f, indent=4, ensure_ascii=False)
        self.settings = settings_dict

    # ---------- ЯЗЫКИ ----------
    def load_language(self, lang_code):
        path = f"kernel/languages/{lang_code}.json"
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
        if lang_code != 'ru':
            return self.load_language('ru')
        return {}

    def reload_language(self, lang_code=None):
        if not self._is_call_allowed():
            raise PermissionError("Доступ запрещён")
        if lang_code is None:
            lang_code = self.settings.get('language', 'ru')
        self.language_code = lang_code
        self.translations = self.load_language(lang_code)

    def get_text(self, key, default=None):
        return self.translations.get(key, default or key)

    def get_system_info(self):
        return f"{self.system_name} v{self.version}"

    # ---------- ПРИЛОЖЕНИЯ ----------
    def scan_apps(self):
        apps = []
        if os.path.exists(self.apps_dir):
            for file in os.listdir(self.apps_dir):
                if file.endswith(".py"):
                    apps.append(file[:-3])
        return apps

    def list_apps(self):
        return self.available_apps

    # ---------- ПОЛУЧЕНИЕ ТЕКУЩЕЙ РАСКЛАДКИ (Windows) ----------
    def get_current_layout(self):
        """Возвращает текущую раскладку Windows (RU, EN, DE, FR)"""
        try:
            import ctypes
            hwnd = ctypes.windll.user32.GetForegroundWindow()
            thread_id = ctypes.windll.user32.GetWindowThreadProcessId(hwnd, None)
            hkl = ctypes.windll.user32.GetKeyboardLayout(thread_id)
            lang_id = hkl & 0xFFFF
            lang_map = {
                0x0419: 'RU',
                0x0409: 'EN',
                0x0407: 'DE',
                0x040C: 'FR',
            }
            return lang_map.get(lang_id, 'RU')
        except:
            return 'RU'

    # ---------- ВЫПОЛНЕНИЕ КОМАНД (заглушка) ----------
    def execute_command(self, cmd):
        # В реальности здесь вызов CommandHandler, но для простоты оставим
        return "Команда не обработана"

    # ---------- ЗАПУСК ПРИЛОЖЕНИЙ ----------
    def run_app_interactive(self, name, args=None, output_callback=None, end_callback=None):
        if not self._is_call_allowed():
            if end_callback:
                end_callback()
            return False
        if name not in self.available_apps:
            if end_callback:
                end_callback()
            return False
        script_path = os.path.join(self.apps_dir, name + ".py")
        cmd = [sys.executable, script_path]
        if args:
            cmd.extend(args)
        try:
            self.current_process = subprocess.Popen(
                cmd,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                bufsize=1,
                universal_newlines=True
            )
            self.process_stdin = self.current_process.stdin

            def reader(pipe, callback):
                try:
                    for line in iter(pipe.readline, ''):
                        if callback:
                            callback(line)
                except:
                    pass
                finally:
                    pipe.close()

            if output_callback:
                t_out = threading.Thread(target=reader, args=(self.current_process.stdout, output_callback))
                t_err = threading.Thread(target=reader, args=(self.current_process.stderr, output_callback))
                t_out.daemon = True
                t_err.daemon = True
                t_out.start()
                t_err.start()

            def wait_process():
                self.current_process.wait()
                if end_callback:
                    end_callback()
                self.current_process = None
                self.process_stdin = None

            t_wait = threading.Thread(target=wait_process)
            t_wait.daemon = True
            t_wait.start()
            return True
        except Exception as e:
            if end_callback:
                end_callback()
            return False

    def send_input_to_app(self, text):
        if not self._is_call_allowed():
            return False
        if self.current_process and self.process_stdin:
            try:
                self.process_stdin.write(text + '\n')
                self.process_stdin.flush()
                return True
            except:
                return False
        return False

    def is_app_running(self):
        if not self._is_call_allowed():
            return False
        return self.current_process is not None and self.current_process.poll() is None

    def run_inline_app(self, name, parent, close_callback=None):
        if not self._is_call_allowed():
            return False, "Доступ запрещён"
        if name not in self.available_apps:
            return False, "Приложение не найдено"
        try:
            module = __import__(f"apps.{name}", fromlist=["run"])
            if hasattr(module, "run"):
                if close_callback:
                    parent.on_close = close_callback
                module.run(parent)
                return True, "Приложение запущено"
            else:
                return False, "Нет функции run"
        except Exception as e:
            return False, str(e)