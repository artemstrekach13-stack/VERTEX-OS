import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import os
import shutil
import sys

# Попытка импортировать Pillow для изображений
try:
    from PIL import Image, ImageTk
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

ENCODING = "utf-8"
IMAGE_EXTS = (".png", ".jpg", ".jpeg", ".gif", ".bmp", ".webp")

# Цветовая схема (тёмная)
COLORS = {
    "bg": "#1e1e1e",
    "fg": "#ffffff",
    "bg_light": "#2d2d2d",
    "bg_dark": "#0c0c0c",
    "accent": "#0078d7",
    "accent_hover": "#1a8cff",
    "border": "#3a3a3a"
}

def run_gui(container, args):
    """
    Файловый проводник для VERTEX OS.
    """
    ROOT_DIR = os.path.abspath(os.getcwd())

    # Настройка стилей ttk для дерева
    style = ttk.Style()
    style.theme_use("clam")
    style.configure("Treeview",
                    background=COLORS["bg_dark"],
                    foreground=COLORS["fg"],
                    fieldbackground=COLORS["bg_dark"],
                    borderwidth=0)
    style.configure("Treeview.Heading",
                    background=COLORS["bg_light"],
                    foreground=COLORS["fg"],
                    font=("Segoe UI", 10, "bold"))
    style.map("Treeview",
              background=[("selected", COLORS["accent"])],
              foreground=[("selected", COLORS["fg"])])

    # Основной контейнер
    container.configure(bg=COLORS["bg"])

    # ---- Верхняя панель навигации ----
    top = tk.Frame(container, bg=COLORS["bg_light"], height=40)
    top.pack(fill="x", padx=4, pady=4)
    top.pack_propagate(False)

    nav_frame = tk.Frame(top, bg=COLORS["bg_light"])
    nav_frame.pack(side="left", padx=4)

    def make_btn(text, cmd, width=8):
        btn = tk.Button(nav_frame, text=text, command=cmd, width=width,
                        bg=COLORS["bg_dark"], fg=COLORS["fg"],
                        relief=tk.FLAT, font=("Segoe UI", 9),
                        activebackground=COLORS["accent"], activeforeground=COLORS["fg"])
        btn.pack(side="left", padx=2)
        return btn

    btn_back = make_btn("← Назад", None)
    btn_forward = make_btn("Вперёд →", None)
    btn_up = make_btn("Вверх", None)
    btn_refresh = make_btn("⟳ Обновить", None)

    # Поле пути
    path_var = tk.StringVar(value=ROOT_DIR)
    path_entry = tk.Entry(top, textvariable=path_var, font=("Segoe UI", 10),
                          bg=COLORS["bg_dark"], fg=COLORS["fg"],
                          insertbackground=COLORS["fg"], relief=tk.FLAT)
    path_entry.pack(side="left", fill="x", expand=True, padx=8, ipady=2)

    # Панель действий
    action_frame = tk.Frame(top, bg=COLORS["bg_light"])
    action_frame.pack(side="right", padx=4)

    def make_action_btn(text, cmd):
        btn = tk.Button(action_frame, text=text, command=cmd,
                        bg=COLORS["bg_dark"], fg=COLORS["fg"],
                        relief=tk.FLAT, font=("Segoe UI", 9),
                        activebackground=COLORS["accent"], activeforeground=COLORS["fg"])
        btn.pack(side="left", padx=2)
        return btn

    btn_new_file = make_action_btn("Новый файл", None)
    btn_new_folder = make_action_btn("Новая папка", None)
    btn_delete = make_action_btn("Удалить", None)
    btn_save = make_action_btn("Сохранить", None)
    btn_open_system = make_action_btn("Открыть в системе", None)

    # ---- Основная область ----
    main = tk.Frame(container, bg=COLORS["bg"])
    main.pack(fill="both", expand=True, padx=4, pady=(0,4))

    # Левая панель (список файлов)
    left = tk.Frame(main, bg=COLORS["bg"])
    left.pack(side="left", fill="both", expand=True, padx=(0,4))
    left.pack_propagate(False)
    left.config(width=400)  # начальная ширина

    # Поиск
    search_var = tk.StringVar()
    search_entry = tk.Entry(left, textvariable=search_var, font=("Segoe UI", 10),
                            bg=COLORS["bg_dark"], fg=COLORS["fg"],
                            insertbackground=COLORS["fg"], relief=tk.FLAT)
    search_entry.pack(fill="x", pady=(0,4), ipady=2)

    # Дерево файлов
    cols = ("name", "type", "size")
    tree = ttk.Treeview(left, columns=cols, show="headings", selectmode="browse")
    tree.heading("name", text="Имя")
    tree.heading("type", text="Тип")
    tree.heading("size", text="Размер")
    tree.column("name", width=220)
    tree.column("type", width=80, anchor="center")
    tree.column("size", width=80, anchor="e")
    tree.pack(fill="both", expand=True)

    # Правая панель (просмотр)
    right = tk.Frame(main, bg=COLORS["bg"])
    right.pack(side="right", fill="both", expand=True)

    editor_title = tk.Label(right, text="Файл: —", anchor="w", bg=COLORS["bg"],
                            fg=COLORS["fg"], font=("Segoe UI", 12, "bold"))
    editor_title.pack(fill="x", padx=4, pady=(4,0))

    viewer_frame = tk.Frame(right, bg=COLORS["bg"])
    viewer_frame.pack(fill="both", expand=True, padx=4, pady=4)

    text_area = tk.Text(viewer_frame, wrap="word", font=("Consolas", 11),
                        bg=COLORS["bg_dark"], fg=COLORS["fg"],
                        insertbackground=COLORS["fg"], relief=tk.FLAT)
    img_canvas = tk.Canvas(viewer_frame, bg=COLORS["bg_dark"], highlightthickness=0)

    _image_cache = {"photo": None, "pil_image": None, "path": None}

    # ---- Состояние ----
    state = {
        "current_dir": ROOT_DIR,
        "history": [ROOT_DIR],
        "history_index": 0,
        "current_file": None,
        "modified": False
    }

    # ---- Вспомогательные функции ----
    def in_root(path):
        try:
            path = os.path.abspath(path)
            return os.path.commonpath([ROOT_DIR, path]) == ROOT_DIR
        except Exception:
            return False

    def format_size(n):
        try:
            n = int(n)
        except Exception:
            return ""
        if n < 1024:
            return f"{n} B"
        if n < 1024*1024:
            return f"{n//1024} KB"
        return f"{n//1024//1024} MB"

    def set_path(p, push_history=True):
        p = os.path.abspath(p)
        if not in_root(p):
            messagebox.showwarning("Доступ запрещён", "Нельзя выходить за пределы корня ОС.")
            return
        if not os.path.isdir(p):
            messagebox.showwarning("Ошибка", "Указанный путь не является папкой.")
            return
        state["current_dir"] = p
        path_var.set(p)
        load_dir(p)
        if push_history:
            hi = state["history_index"]
            state["history"] = state["history"][:hi+1]
            state["history"].append(p)
            state["history_index"] = len(state["history"]) - 1
        update_nav_buttons()

    def load_dir(path):
        tree.delete(*tree.get_children())
        try:
            items = sorted(os.listdir(path), key=lambda x: (not os.path.isdir(os.path.join(path, x)), x.lower()))
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось открыть папку:\n{e}")
            return
        q = search_var.get().strip().lower()
        for name in items:
            if q and q not in name.lower():
                continue
            full = os.path.join(path, name)
            if os.path.isdir(full):
                tree.insert("", "end", values=(name, "Папка", ""))
            else:
                try:
                    size = os.path.getsize(full)
                except Exception:
                    size = 0
                tree.insert("", "end", values=(name, "Файл", format_size(size)))

    def update_nav_buttons():
        idx = state["history_index"]
        btn_back.config(state="normal" if idx > 0 else "disabled")
        btn_forward.config(state="normal" if idx < len(state["history"]) - 1 else "disabled")
        btn_up.config(state="normal" if state["current_dir"] != ROOT_DIR else "disabled")

    def go_back():
        if state["history_index"] > 0:
            state["history_index"] -= 1
            set_path(state["history"][state["history_index"]], push_history=False)

    def go_forward():
        if state["history_index"] < len(state["history"]) - 1:
            state["history_index"] += 1
            set_path(state["history"][state["history_index"]], push_history=False)

    def go_up():
        cur = state["current_dir"]
        parent = os.path.dirname(cur)
        if in_root(parent):
            set_path(parent)

    def refresh():
        load_dir(state["current_dir"])

    def open_selected_or_enter(event=None):
        sel = tree.selection()
        if not sel:
            return
        values = tree.item(sel[0])["values"]
        if not values:
            return
        name, typ, _ = values
        full = os.path.join(state["current_dir"], name)
        if typ == "Папка":
            set_path(full)
        else:
            open_file(full)

    def open_file(path):
        if not in_root(path):
            messagebox.showwarning("Доступ запрещён", "Нельзя открывать файлы за пределами корня ОС.")
            return
        ext = os.path.splitext(path)[1].lower()
        if ext in IMAGE_EXTS:
            show_image(path)
        else:
            show_text_file(path)

    def show_text_file(path):
        try:
            with open(path, "r", encoding=ENCODING) as f:
                content = f.read()
            img_canvas.pack_forget()
            text_area.pack(fill="both", expand=True)
            text_area.delete("1.0", tk.END)
            text_area.insert("1.0", content)
            editor_title.config(text=f"Файл: {os.path.relpath(path, ROOT_DIR)}")
            state["current_file"] = path
            state["modified"] = False
            _image_cache["photo"] = None
            _image_cache["pil_image"] = None
            _image_cache["path"] = None
        except Exception:
            text_area.pack(fill="both", expand=True)
            text_area.delete("1.0", tk.END)
            text_area.insert("1.0", "⚠ Не удалось открыть файл как текст")
            editor_title.config(text=f"Файл: {os.path.relpath(path, ROOT_DIR)} (не текст)")
            state["current_file"] = None
            state["modified"] = False

    def show_image(path):
        try:
            text_area.pack_forget()
            img_canvas.pack(fill="both", expand=True)
            container.update_idletasks()
            w = img_canvas.winfo_width() or 400
            h = img_canvas.winfo_height() or 300

            if PIL_AVAILABLE:
                img = Image.open(path)
                _image_cache["pil_image"] = img.copy()
                thumb = img.copy()
                thumb.thumbnail((w, h), Image.LANCZOS)
                photo = ImageTk.PhotoImage(thumb)
                _image_cache["photo"] = photo
                _image_cache["path"] = path
                img_canvas.delete("all")
                img_canvas.create_image(w//2, h//2, image=photo, anchor="center")
            else:
                photo = tk.PhotoImage(file=path)
                _image_cache["photo"] = photo
                _image_cache["path"] = path
                img_canvas.delete("all")
                img_canvas.create_image(w//2, h//2, image=photo, anchor="center")

            editor_title.config(text=f"Изображение: {os.path.relpath(path, ROOT_DIR)}")
            state["current_file"] = path
            state["modified"] = False
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось показать изображение:\n{e}")
            show_text_file(path)

    def resize_image_on_canvas(event=None):
        path = _image_cache.get("path")
        if not path:
            return
        try:
            if PIL_AVAILABLE and _image_cache.get("pil_image") is not None:
                img = _image_cache["pil_image"].copy()
                w = img_canvas.winfo_width() or 400
                h = img_canvas.winfo_height() or 300
                img.thumbnail((w, h), Image.LANCZOS)
                photo = ImageTk.PhotoImage(img)
                _image_cache["photo"] = photo
                img_canvas.delete("all")
                img_canvas.create_image(w//2, h//2, image=photo, anchor="center")
        except Exception:
            pass

    def create_folder():
        name = simpledialog.askstring("Новая папка", "Имя папки:", parent=container)
        if not name:
            return
        safe = "".join(c for c in name if c not in ("/","\\",":","*","?","\"","<",">","|")).strip()
        if not safe:
            messagebox.showwarning("Ошибка", "Неверное имя папки.")
            return
        new = os.path.join(state["current_dir"], safe)
        try:
            os.makedirs(new, exist_ok=False)
            refresh()
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось создать папку:\n{e}")

    def create_file():
        name = simpledialog.askstring("Новый файл", "Имя файла (с расширением):", parent=container)
        if not name:
            return
        safe = "".join(c for c in name if c not in ("/","\\",":","*","?","\"","<",">","|")).strip()
        if not safe:
            messagebox.showwarning("Ошибка", "Неверное имя файла.")
            return
        new = os.path.join(state["current_dir"], safe)
        if os.path.exists(new):
            messagebox.showwarning("Ошибка", "Файл уже существует.")
            return
        try:
            with open(new, "w", encoding=ENCODING) as f:
                f.write("")
            refresh()
            open_file(new)
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось создать файл:\n{e}")

    def delete_item():
        sel = tree.selection()
        if not sel:
            return
        values = tree.item(sel[0])["values"]
        if not values:
            return
        name, typ, _ = values
        full = os.path.join(state["current_dir"], name)
        if not messagebox.askyesno("Удалить", f"Удалить '{name}'?"):
            return
        try:
            if typ == "Папка":
                shutil.rmtree(full)
            else:
                os.remove(full)
            if state["current_file"] and os.path.abspath(state["current_file"]) == os.path.abspath(full):
                text_area.delete("1.0", tk.END)
                state["current_file"] = None
                editor_title.config(text="Файл: —")
            refresh()
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось удалить:\n{e}")

    def save_file():
        if not state["current_file"]:
            messagebox.showinfo("Сохранить", "Нет открытого файла для сохранения.")
            return
        ext = os.path.splitext(state["current_file"])[1].lower()
        if ext in IMAGE_EXTS:
            messagebox.showinfo("Сохранить", "Редактирование изображений не поддерживается.")
            return
        try:
            content = text_area.get("1.0", tk.END).rstrip("\n")
            with open(state["current_file"], "w", encoding=ENCODING) as f:
                f.write(content)
            state["modified"] = False
            messagebox.showinfo("Сохранено", f"Сохранено: {os.path.relpath(state['current_file'], ROOT_DIR)}")
            refresh()
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить:\n{e}")

    def open_in_system():
        if not state["current_file"]:
            messagebox.showinfo("Открыть", "Нет выбранного файла.")
            return
        path = state["current_file"]
        try:
            if sys.platform.startswith("win"):
                os.startfile(path)
            elif sys.platform.startswith("darwin"):
                os.system(f'open "{path}"')
            else:
                os.system(f'xdg-open "{path}" >/dev/null 2>&1 &')
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось открыть файл в системе:\n{e}")

    # ---- Привязка команд к кнопкам ----
    btn_back.config(command=go_back)
    btn_forward.config(command=go_forward)
    btn_up.config(command=go_up)
    btn_refresh.config(command=refresh)
    btn_new_folder.config(command=create_folder)
    btn_new_file.config(command=create_file)
    btn_delete.config(command=delete_item)
    btn_save.config(command=save_file)
    btn_open_system.config(command=open_in_system)

    # ---- События ----
    tree.bind("<Double-1>", open_selected_or_enter)
    tree.bind("<Return>", open_selected_or_enter)
    search_var.trace_add("write", lambda *a: load_dir(state["current_dir"]))
    img_canvas.bind("<Configure>", resize_image_on_canvas)

    # Горячие клавиши
    container.bind_all("<Control-s>", lambda e: save_file())
    container.bind_all("<Control-n>", lambda e: create_file())
    container.bind_all("<Control-Shift-N>", lambda e: create_folder())
    container.bind_all("<Delete>", lambda e: delete_item())

    # ---- Инициализация ----
    set_path(ROOT_DIR, push_history=False)
    update_nav_buttons()