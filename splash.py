import json
import math
import os
import sys
import tkinter as tk

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATE_FILE = os.path.join(BASE_DIR, "state.json")

TEXTS = {
    "uz": {
        "on_title": "SALOM!",
        "on_body": "Sizga bu personajni taqdim qildim, bemalol foydalanavering.",
        "off_title": "O'CHIRILDI",
        "off_body": "Siz muvaffaqiyatli o'chirdingiz.",
    },
    "en": {
        "on_title": "HELLO!",
        "on_body": "I have presented this character to you — feel free to use it.",
        "off_title": "DISABLED",
        "off_body": "You have successfully turned it off.",
    },
}


def load_lang() -> str:
    if not os.path.exists(STATE_FILE):
        return "uz"
    try:
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        return "en" if data.get("lang") == "en" else "uz"
    except Exception:
        return "uz"


class FullscreenSplash:
    def __init__(self, mode: str, lang: str, duration_ms: int = 3000) -> None:
        self.mode = mode
        self.lang = "en" if lang == "en" else "uz"
        self.duration_ms = duration_ms
        self.tick = 0

        self.root = tk.Tk()
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)

        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        self.root.geometry(f"{sw}x{sh}+0+0")

        bg = "#090d16"
        self.root.configure(bg=bg)
        try:
            self.root.attributes("-alpha", 0.94)
        except tk.TclError:
            pass

        self.canvas = tk.Canvas(self.root, width=sw, height=sh, bg=bg, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

        self.cx = sw // 2
        self.cy = sh // 2

        self.canvas.bind("<Button-1>", lambda _e: self.root.destroy())
        self.root.bind("<Escape>", lambda _e: self.root.destroy())

        self.animate()
        self.root.after(self.duration_ms, self.root.destroy)

    def draw_steve(self, cx: int, cy: int, bob: int, accent: str) -> None:
        p = 14
        ox = cx - (4 * p)
        oy = cy - (5 * p) + bob

        # Glow ring
        self.canvas.create_oval(
            cx - 105, cy - 95 + bob, cx + 105, cy + 95 + bob,
            outline=accent, width=3
        )

        # Hair
        hair = [
            (0, 0), (1, 0), (2, 0), (3, 0), (4, 0), (5, 0), (6, 0), (7, 0),
            (0, 1), (7, 1),
        ]
        for gx, gy in hair:
            self.canvas.create_rectangle(
                ox + gx * p, oy + gy * p, ox + (gx + 1) * p, oy + (gy + 1) * p,
                fill="#3b2314", outline=""
            )

        # Face
        for gy in range(1, 8):
            cols = range(1, 7) if gy == 1 else range(0, 8)
            for gx in cols:
                color = "#d69e76"
                if gy in (3, 4) and gx in (1, 2, 5, 6):
                    color = "#ffffff" if gx in (1, 6) else "#3c5aa6"
                if gy == 5 and gx in (3, 4):
                    color = "#9e6b4b"
                if gy == 6 and gx in (2, 3, 4, 5):
                    color = "#5c331c"
                self.canvas.create_rectangle(
                    ox + gx * p, oy + gy * p, ox + (gx + 1) * p, oy + (gy + 1) * p,
                    fill=color, outline=""
                )

    def animate(self) -> None:
        self.tick += 1
        self.canvas.delete("all")

        bob = int(math.sin(self.tick * 0.22) * 10)
        is_off = self.mode == "off"
        accent = "#ef4444" if is_off else "#eab308"

        t = TEXTS[self.lang]
        title = t["off_title"] if is_off else t["on_title"]
        body = t["off_body"] if is_off else t["on_body"]

        self.draw_steve(self.cx, self.cy - 55, bob, accent)

        self.canvas.create_text(
            self.cx, self.cy + 85,
            text=title, fill=accent, font=("Segoe UI", 36, "bold")
        )
        self.canvas.create_text(
            self.cx, self.cy + 140,
            text=body, fill="#f8fafc", font=("Segoe UI", 20, "bold"),
            width=int(self.root.winfo_screenwidth() * 0.8), justify="center"
        )

        # Progress bar (3s countdown)
        ratio = max(0.0, 1.0 - (self.tick * 40) / self.duration_ms)
        bar_w = 420
        x0 = self.cx - bar_w // 2
        y0 = self.cy + 195
        self.canvas.create_rectangle(x0, y0, x0 + bar_w, y0 + 10, fill="#1e293b", outline="")
        self.canvas.create_rectangle(x0, y0, x0 + int(bar_w * ratio), y0 + 10, fill=accent, outline="")

        self.root.after(40, self.animate)


def main() -> None:
    mode = "on"
    lang = load_lang()
    args = sys.argv[1:]
    for i, a in enumerate(args):
        if a == "--mode" and i + 1 < len(args):
            mode = "off" if args[i + 1].lower() == "off" else "on"
        elif a == "--lang" and i + 1 < len(args):
            val = args[i + 1].strip().lower()
            lang = "en" if val in ("2", "en", "eng", "english") else "uz"

    FullscreenSplash(mode=mode, lang=lang, duration_ms=3000).root.mainloop()


if __name__ == "__main__":
    main()
