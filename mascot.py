import json
import math
import os
import subprocess
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATE_FILE = os.path.join(BASE_DIR, "state.json")
CHECKER_PY = os.path.join(BASE_DIR, "checker.py")


def load_lang() -> str:
    if not os.path.exists(STATE_FILE):
        return "uz"
    try:
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        return "en" if data.get("lang") == "en" else "uz"
    except Exception:
        return "uz"


def is_enabled() -> bool:
    if not os.path.exists(STATE_FILE):
        return True
    try:
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        return bool(data.get("enabled", True))
    except Exception:
        return True


def run_checker_async(target: str, lang: str) -> None:
    py_cmd = sys.executable or "python"
    args = [py_cmd, CHECKER_PY, "--lang", "2" if lang == "en" else "1", target]
    creation_flags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
    subprocess.Popen(args, cwd=BASE_DIR, creationflags=creation_flags)


class SteveMascot:
    def __init__(self) -> None:
        self.lang = load_lang()
        self.root = tk.Tk()
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)

        # Transparent-like key color on Windows
        self.bg_key = "#010203"
        self.root.config(bg=self.bg_key)
        try:
            self.root.wm_attributes("-transparentcolor", self.bg_key)
        except tk.TclError:
            pass

        self.size = 96
        self.canvas = tk.Canvas(
            self.root,
            width=self.size,
            height=self.size,
            bg=self.bg_key,
            highlightthickness=0,
        )
        self.canvas.pack()

        # Position at bottom-right
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        self.base_x = sw - self.size - 28
        self.base_y = sh - self.size - 80
        self.root.geometry(f"{self.size}x{self.size}+{self.base_x}+{self.base_y}")

        self.drag_offset_x = 0
        self.drag_offset_y = 0
        self.moved = False
        self.tick = 0

        self.draw_steve_meme(0)

        self.canvas.bind("<ButtonPress-1>", self.on_press)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_release)
        self.canvas.bind("<Button-3>", self.on_right_click)

        self.animate()

    def draw_steve_meme(self, bob: int) -> None:
        self.canvas.delete("all")
        p = 6  # pixel block size
        ox, oy = 16, 12 + bob

        # Shadow
        self.canvas.create_oval(
            24, 82, 72, 92, fill="#000000", outline="", stipple="gray50"
        )

        # Hair (dark brown)
        hair_coords = [
            (0, 0), (1, 0), (2, 0), (3, 0), (4, 0), (5, 0), (6, 0), (7, 0),
            (0, 1), (7, 1),
        ]
        for gx, gy in hair_coords:
            self.canvas.create_rectangle(
                ox + gx * p, oy + gy * p, ox + (gx + 1) * p, oy + (gy + 1) * p,
                fill="#3b2314", outline=""
            )

        # Face (Steve skin)
        for gy in range(1, 8):
            for gx in range(1, 7) if gy == 1 else range(0, 8):
                color = "#d69e76"
                if gy in (3, 4) and gx in (1, 2, 5, 6):
                    color = "#ffffff" if gx in (1, 6) else "#3c5aa6"  # meme eyes
                if gy == 5 and gx in (3, 4):
                    color = "#9e6b4b"  # nose
                if gy == 6 and gx in (2, 3, 4, 5):
                    color = "#5c331c"  # mouth
                self.canvas.create_rectangle(
                    ox + gx * p, oy + gy * p, ox + (gx + 1) * p, oy + (gy + 1) * p,
                    fill=color, outline=""
                )

        # Mini badge: "SCAN"
        self.canvas.create_rectangle(
            18, 2, 78, 16, fill="#eab308", outline="#111827"
        )
        self.canvas.create_text(
            48, 9, text="SCAN", fill="#111827", font=("Consolas", 8, "bold")
        )

    def animate(self) -> None:
        self.tick += 1
        bob = int(math.sin(self.tick * 0.18) * 4)
        self.draw_steve_meme(bob)
        self.root.after(45, self.animate)

    def on_press(self, event) -> None:
        self.drag_offset_x = event.x
        self.drag_offset_y = event.y
        self.moved = False

    def on_drag(self, event) -> None:
        self.moved = True
        x = self.root.winfo_x() + event.x - self.drag_offset_x
        y = self.root.winfo_y() + event.y - self.drag_offset_y
        self.root.geometry(f"+{x}+{y}")

    def on_release(self, _event) -> None:
        if not self.moved:
            self.open_prompt()

    def on_right_click(self, _event) -> None:
        self.root.destroy()

    def open_prompt(self) -> None:
        self.lang = load_lang()
        if not is_enabled():
            msg = (
                "Plagin OFF holatda. Yoqish uchun on.bat bosing."
                if self.lang == "uz"
                else "Plugin is OFF. Run on.bat to enable."
            )
            messagebox.showwarning("Link & Bug Checker", msg)
            return

        title = "Steve Checker"
        prompt = (
            "Sayt manzilini yozing (masalan: https://example.com)\nYoki 'yoq' / bo'sh qoldirib papka tanlang:"
            if self.lang == "uz"
            else "Enter site URL (e.g. https://example.com)\nOr type 'no' / leave blank to pick a folder:"
        )
        url = simpledialog.askstring(title, prompt, parent=self.root)
        if url is None:
            return

        clean = url.strip()
        if clean == "" or clean.lower() in ("no", "yoq", "yo'q", "n"):
            folder_title = (
                "Tekshiriladigan papkani tanlang"
                if self.lang == "uz"
                else "Select folder to scan"
            )
            folder = filedialog.askdirectory(title=folder_title, parent=self.root)
            if not folder:
                return
            run_checker_async("no", self.lang)
        else:
            run_checker_async(clean, self.lang)


if __name__ == "__main__":
    SteveMascot().root.mainloop()
