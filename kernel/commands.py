import time
import random
import math
import datetime
import os
import sys
import platform
import subprocess
import json

class CommandHandler:
    def __init__(self, kernel):
        self.kernel = kernel
        self._math_functions = {
            "sin": math.sin, "cos": math.cos, "tan": math.tan,
            "sqrt": math.sqrt, "log": math.log, "log10": math.log10,
            "exp": math.exp, "pi": math.pi, "e": math.e
        }

    def execute(self, cmd):
        parts = cmd.split()
        if not parts:
            return None
        command = parts[0].lower()
        args = parts[1:]

        get_text = self.kernel.get_text

        # ---------- БАЗОВЫЕ КОМАНДЫ ----------
        if command in ("помощь", "help", "?"):
            return self._help_text()
        elif command in ("очистить", "clear"):
            return "CLEAR"
        elif command in ("выход", "exit", "quit"):
            return "EXIT"
        elif command in ("эхо", "echo"):
            if args:
                return " ".join(args)
            else:
                return get_text("echo_empty")

        # ---------- ВРЕМЯ И ДАТА ----------
        elif command in ("время", "time"):
            return get_text("time_now") + time.strftime("%H:%M:%S")
        elif command in ("дата", "date"):
            return get_text("date_now") + time.strftime("%d.%m.%Y")
        elif command in ("календарь", "cal"):
            now = datetime.datetime.now()
            return self._calendar(now.year, now.month)
        elif command == "uptime":
            return self._uptime()

        # ---------- СИСТЕМНАЯ ИНФОРМАЦИЯ ----------
        elif command in ("система", "sysinfo", "osinfo"):
            return self._system_info()
        elif command == "версия":
            return f"{self.kernel.system_name} v{self.kernel.version}"
        elif command == "whoami":
            return os.getlogin()
        elif command == "hostname":
            return platform.node()
        elif command == "путь":
            return os.getcwd()
        elif command in ("список", "apps", "list"):
            apps = self.kernel.list_apps()
            if apps:
                return get_text("apps_available") + "\n" + "\n".join("  • " + app for app in apps)
            else:
                return get_text("no_apps")

        # ---------- МАТЕМАТИКА ----------
        elif command == "калькулятор":
            if args:
                try:
                    expr = " ".join(args)
                    # Безопасный eval с ограниченным доступом
                    result = eval(expr, {"__builtins__": {}}, self._math_functions)
                    return f"{expr} = {result}"
                except Exception as e:
                    return f"Ошибка: {e}"
            else:
                return "калькулятор <выражение>"
        elif command == "sqrt":
            if args:
                try:
                    num = float(args[0])
                    return f"√{num} = {math.sqrt(num)}"
                except:
                    return "Ошибка: введите число"
        elif command == "sin":
            if args:
                try:
                    num = float(args[0])
                    return f"sin({num}) = {math.sin(num)}"
                except:
                    return "Ошибка: введите число"
        elif command == "cos":
            if args:
                try:
                    num = float(args[0])
                    return f"cos({num}) = {math.cos(num)}"
                except:
                    return "Ошибка: введите число"
        elif command == "tan":
            if args:
                try:
                    num = float(args[0])
                    return f"tan({num}) = {math.tan(num)}"
                except:
                    return "Ошибка: введите число"
        elif command == "log":
            if args:
                try:
                    num = float(args[0])
                    return f"log({num}) = {math.log(num)}"
                except:
                    return "Ошибка: введите число"
        elif command == "exp":
            if args:
                try:
                    num = float(args[0])
                    return f"exp({num}) = {math.exp(num)}"
                except:
                    return "Ошибка: введите число"
        elif command == "pi":
            return f"π = {math.pi}"
        elif command == "e":
            return f"e = {math.e}"

        # ---------- ГЕНЕРАТОРЫ ----------
        elif command == "рандом":
            if args:
                try:
                    a = int(args[0]) if len(args) > 0 else 0
                    b = int(args[1]) if len(args) > 1 else 100
                    return f"Случайное число: {random.randint(a, b)}"
                except:
                    return "Ошибка: введите два числа (диапазон)"
            else:
                return f"Случайное число: {random.randint(0, 100)}"
        elif command == "пароль":
            length = int(args[0]) if args and args[0].isdigit() else 12
            chars = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!@#$%^&*()"
            password = ''.join(random.choice(chars) for _ in range(length))
            return f"Пароль ({length} символов): {password}"
        elif command == "uuid":
            import uuid
            return str(uuid.uuid4())

        # ---------- ФАЙЛОВАЯ СИСТЕМА ----------
        elif command == "ls":
            try:
                files = os.listdir(".")
                return "Содержимое текущей папки:\n" + "\n".join(f"  {f}" for f in files)
            except Exception as e:
                return f"Ошибка: {e}"
        elif command == "pwd":
            return os.getcwd()
        elif command == "mkdir":
            if args:
                try:
                    os.mkdir(args[0])
                    return f"Папка '{args[0]}' создана"
                except Exception as e:
                    return f"Ошибка: {e}"
            else:
                return "mkdir <имя>"
        elif command == "touch":
            if args:
                try:
                    with open(args[0], 'a') as f:
                        pass
                    return f"Файл '{args[0]}' создан"
                except Exception as e:
                    return f"Ошибка: {e}"
            else:
                return "touch <имя>"
        elif command == "rm":
            if args:
                try:
                    os.remove(args[0])
                    return f"Файл '{args[0]}' удалён"
                except Exception as e:
                    return f"Ошибка: {e}"
            else:
                return "rm <имя>"
        elif command == "rmdir":
            if args:
                try:
                    os.rmdir(args[0])
                    return f"Папка '{args[0]}' удалена"
                except Exception as e:
                    return f"Ошибка: {e}"
            else:
                return "rmdir <имя>"
        elif command == "cat":
            if args:
                try:
                    with open(args[0], 'r', encoding='utf-8') as f:
                        return f.read()
                except Exception as e:
                    return f"Ошибка: {e}"
            else:
                return "cat <имя>"

        # ---------- СЕТЬ ----------
        elif command == "ip":
            try:
                import socket
                hostname = socket.gethostname()
                ip = socket.gethostbyname(hostname)
                return f"IP-адрес: {ip}"
            except:
                return "Не удалось определить IP"
        elif command == "ping":
            if args:
                try:
                    result = subprocess.run(["ping", "-c", "1", args[0]], capture_output=True, text=True, timeout=3)
                    return result.stdout if result.stdout else "Нет ответа"
                except:
                    return "Ошибка: команда ping недоступна"
            else:
                return "ping <адрес>"

        # ---------- КАЛЕНДАРЬ ----------
        elif command == "календарь":
            now = datetime.datetime.now()
            return self._calendar(now.year, now.month)
        elif command == "календарь_год":
            if args and args[0].isdigit():
                year = int(args[0])
                return self._calendar_year(year)
            else:
                return self._calendar_year(datetime.datetime.now().year)

        # ---------- ИГРЫ И ШУТКИ ----------
        elif command == "монетка":
            return f"Монетка: {'Орёл' if random.choice([True, False]) else 'Решка'}"
        elif command == "кубик":
            return f"Кубик: {random.randint(1, 6)}"
        elif command == "угадай":
            number = random.randint(1, 100)
            return "Я загадал число от 1 до 100. Попробуй угадать! (команда: угадай_ответ <число>)"
        elif command == "угадай_ответ":
            if args and args[0].isdigit():
                guess = int(args[0])
                if not hasattr(self, '_guess_number'):
                    self._guess_number = random.randint(1, 100)
                if guess == self._guess_number:
                    self._guess_number = None
                    return "Поздравляю! Ты угадал!"
                elif guess < self._guess_number:
                    return "Загаданное число больше"
                else:
                    return "Загаданное число меньше"
            else:
                return "угадай_ответ <число>"
        elif command == "анекдот":
            jokes = [
                "— Доктор, у меня галлюцинации: мне кажется, я Коля! — А вы и есть Коля. — Ой, а я и не знал!",
                "Программист — это устройство для преобразования кофе в код.",
                "— Почему вы не используете Python? — Потому что я люблю жизнь.",
                "Есть два способа писать код: простой и правильный. Простой способ — это правильный способ.",
            ]
            return random.choice(jokes)
        elif command == "цитата":
            quotes = [
                "«Дважды два — четыре, а не пять, даже если очень хочется» — Сталин",
                "«Всё гениальное — просто» — народная мудрость",
                "«Работает? Не трогай!» — закон Мерфи",
                "«Жизнь — как коробка конфет, никогда не знаешь, что попадётся» — Форрест Гамп"
            ]
            return random.choice(quotes)
        elif command == "коровка":
            cow = r"""
        ________
        <  Му-у!  >
        --------
               \   ^__^
                \  (oo)\_______
                   (__)\       )\/\
                       ||----w |
                       ||     ||
            """
            return cow

        # ---------- ЗАПУСК ПРИЛОЖЕНИЙ ----------
        elif command in ("параметры", "settings", "настройки"):
            return "LAUNCH_GUI:параметры"
        else:
            if command in self.kernel.list_apps():
                return f"LAUNCH_APP:{command}"
            else:
                return get_text("unknown_command") + command + "\n" + get_text("enter_help")

    # ---------- ВСПОМОГАТЕЛЬНЫЕ МЕТОДЫ ----------
    def _help_text(self):
        return """
═══════════════════════════════════════════════════════════
  ДОСТУПНЫЕ КОМАНДЫ  (40+ команд!)
═══════════════════════════════════════════════════════════

БАЗОВЫЕ:
  помощь / help / ?   - эта справка
  очистить / clear    - очистить экран
  выход / exit / quit - закрыть ОС
  эхо / echo <текст>  - вывести текст

ВРЕМЯ И ДАТА:
  время / time        - текущее время
  дата / date         - текущая дата
  календарь / cal     - календарь на текущий месяц
  календарь_год <год> - календарь на год
  uptime              - время работы системы

СИСТЕМА:
  система / sysinfo   - информация об ОС
  версия              - версия VERTEX OS
  whoami              - имя пользователя
  hostname            - имя компьютера
  путь / pwd          - текущая папка
  список / apps       - список установленных приложений

МАТЕМАТИКА:
  калькулятор <выражение> - вычислить (2+2, sin(0.5) и т.д.)
  sqrt <число>        - квадратный корень
  sin / cos / tan     - тригонометрия
  log <число>         - натуральный логарифм
  exp <число>         - экспонента
  pi / e              - константы

ГЕНЕРАТОРЫ:
  рандом [a] [b]      - случайное число в диапазоне
  пароль [длина]      - сгенерировать пароль
  uuid                - сгенерировать UUID

ФАЙЛЫ:
  ls                  - список файлов в текущей папке
  mkdir <имя>         - создать папку
  touch <имя>         - создать файл
  rm <имя>            - удалить файл
  rmdir <имя>         - удалить папку
  cat <имя>           - показать содержимое файла

СЕТЬ:
  ip                  - показать IP-адрес
  ping <адрес>        - пинг адреса

ИГРЫ И ШУТКИ:
  монетка             - подбросить монетку
  кубик               - бросить кубик
  угадай              - начать игру "угадай число"
  угадай_ответ <число> - ответ в игре
  анекдот             - случайный анекдот
  цитата              - случайная цитата
  коровка             - ASCII-корова

ПРИЛОЖЕНИЯ:
  параметры / settings - открыть настройки
  <имя_приложения>   - запустить приложение из папки apps/

═══════════════════════════════════════════════════════════
"""

    def _calendar(self, year, month):
        import calendar
        return calendar.month(year, month)

    def _calendar_year(self, year):
        import calendar
        return calendar.calendar(year)

    def _uptime(self):
        try:
            with open("/proc/uptime", "r") as f:
                uptime_sec = float(f.read().split()[0])
            days = int(uptime_sec // 86400)
            hours = int((uptime_sec % 86400) // 3600)
            minutes = int((uptime_sec % 3600) // 60)
            return f"Время работы: {days} дн. {hours} ч. {minutes} мин."
        except:
            return "Время работы: не определено (не Linux)"

    def _system_info(self):
        info = [
            f"Система: {self.kernel.system_name} v{self.kernel.version}",
            f"Платформа: {platform.system()} {platform.release()}",
            f"Архитектура: {platform.machine()}",
            f"Процессор: {platform.processor()}",
            f"Python: {platform.python_version()}",
            f"Пользователь: {os.getlogin()}",
            f"Хост: {platform.node()}",
            f"Папка ОС: {os.getcwd()}",
            f"Приложений: {len(self.kernel.list_apps())}"
        ]
        return "\n".join(info)