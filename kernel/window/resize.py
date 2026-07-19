import tkinter as tk

class ResizeMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._resize_start = None
        self._edge = None
        self._resizing = False
        self._min_width = 200
        self._min_height = 150

        # Создаём невидимые полосы для захвата
        self._grips = {}
        edges = {
            "n": (0, 0, "left", "top", "right", 12, "size_ns"),
            "s": (0, "bottom", "left", "bottom", "right", 12, "size_ns"),
            "w": (0, 0, "left", "top", 12, "bottom", "size_we"),
            "e": ("right", 0, 12, "top", "right", "bottom", "size_we"),
            "nw": (0, 0, 12, 12, "size_nw_se"),
            "ne": ("right", 0, 12, 12, "size_ne_sw"),
            "sw": (0, "bottom", 12, 12, "size_ne_sw"),
            "se": ("right", "bottom", 12, 12, "size_nw_se")
        }

        for edge, params in edges.items():
            grip = tk.Frame(self, bg="", width=1, height=1, cursor=params[-1])
            grip._edge = edge
            grip.bind("<Button-1>", self._on_grip_press)
            grip.bind("<B1-Motion>", self._on_grip_motion)
            grip.bind("<ButtonRelease-1>", self._on_grip_release)
            # размещаем грип
            if edge == "n":
                grip.place(x=0, y=0, relwidth=1, height=12)
            elif edge == "s":
                grip.place(x=0, rely=1, relwidth=1, height=12, anchor="sw")
            elif edge == "w":
                grip.place(x=0, y=0, width=12, relheight=1)
            elif edge == "e":
                grip.place(x=1, y=0, width=12, relheight=1, anchor="ne")
            elif edge == "nw":
                grip.place(x=0, y=0, width=12, height=12)
            elif edge == "ne":
                grip.place(x=1, y=0, width=12, height=12, anchor="ne")
            elif edge == "sw":
                grip.place(x=0, y=1, width=12, height=12, anchor="sw")
            elif edge == "se":
                grip.place(x=1, y=1, width=12, height=12, anchor="se")
            self._grips[edge] = grip

    def _on_grip_press(self, event):
        self._edge = event.widget._edge
        self._resizing = True
        self._resize_start = (event.x_root, event.y_root,
                              self.winfo_width(), self.winfo_height(),
                              self.winfo_x(), self.winfo_y())
        self.grab_set()

    def _on_grip_motion(self, event):
        if not self._resizing or not self._edge:
            return

        dx = event.x_root - self._resize_start[0]
        dy = event.y_root - self._resize_start[1]
        old_w = self._resize_start[2]
        old_h = self._resize_start[3]
        old_x = self._resize_start[4]
        old_y = self._resize_start[5]

        new_w, new_h, new_x, new_y = old_w, old_h, old_x, old_y
        edge = self._edge

        if "e" in edge:
            new_w = max(self._min_width, old_w + dx)
        if "w" in edge:
            new_w = max(self._min_width, old_w - dx)
            new_x = old_x + dx
        if "s" in edge:
            new_h = max(self._min_height, old_h + dy)
        if "n" in edge:
            new_h = max(self._min_height, old_h - dy)
            new_y = old_y + dy

        self.place_configure(width=new_w, height=new_h, x=new_x, y=new_y)

    def _on_grip_release(self, event):
        if self._resizing:
            self._resizing = False
            self.grab_release()