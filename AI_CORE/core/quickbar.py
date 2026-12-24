import os, tkinter as tk

class QuickBar:
    """زر عائم يفتح شريط سؤال شفافاً أسفل الشاشة، فوق التطبيقات."""
    def __init__(self, root, send):
        self.send, self.open, self.down, self.moved = send, False, False, False
        sw, sh = root.winfo_screenwidth(), root.winfo_screenheight()
        self.dot = d = self.window(root, 0.85)
        self.button = tk.Label(d, text="✦", font=("Segoe UI", 20), width=3, bg="#7c6cff", fg="white", cursor="hand2")
        self.button.pack(ipady=2)
        d.geometry(f"+{sw - 80}+{sh // 2}")
        self.button.bind("<Button-1>", self.press)
        self.button.bind("<B1-Motion>", self.drag)
        self.button.bind("<ButtonRelease-1>", lambda e: None if self.moved else self.toggle())
        self.bar = b = self.window(root, 0.82)
        self.answer = tk.Label(b, text="اسألني وأنت تعمل. Esc للإخفاء.", wraplength=560, justify="right", anchor="e",
                               bg="#16161f", fg="#eeeeee", font=("Segoe UI", 10), padx=14, pady=8)
        self.answer.pack(fill="x")
        self.entry = tk.Entry(b, justify="right", font=("Segoe UI", 13), bg="#2a2a3a", fg="white",
                              insertbackground="white", relief="flat")
        self.entry.pack(fill="x", padx=10, pady=(0, 10), ipady=7)
        self.entry.bind("<Return>", self.submit)
        self.entry.bind("<Escape>", lambda e: self.hide())
        self.entry.bind("<Button-1>", lambda e: self.entry.focus_force())
        w = min(600, sw - 40)
        self.pos = (w, (sw - w) // 2, sh - 60)
        b.withdraw()
        self.hotkey()

    def window(self, root, alpha):
        w = tk.Toplevel(root)
        w.overrideredirect(True); w.attributes("-topmost", True); w.attributes("-alpha", alpha)
        w.configure(bg="#16161f")
        return w

    def press(self, e):
        self.start, self.moved = (e.x_root, e.y_root, e.x, e.y), False

    def drag(self, e):
        if abs(e.x_root - self.start[0]) + abs(e.y_root - self.start[1]) > 6:
            self.moved = True
            self.dot.geometry(f"+{e.x_root - self.start[2]}+{e.y_root - self.start[3]}")

    def place(self):
        """يبقي أسفل الشريط فوق شريط المهام مهما طال الرد."""
        self.bar.update_idletasks()
        w, x, bottom = self.pos
        h = self.bar.winfo_reqheight()
        self.bar.geometry(f"{w}x{h}+{x}+{bottom - h}")

    def show(self):
        self.open = True; self.bar.deiconify(); self.place(); self.entry.focus_force()
        self.button.config(bg="#7c6cff")

    def hide(self):
        self.open = False; self.bar.withdraw()

    def toggle(self):
        self.hide() if self.open else self.show()

    def submit(self, _=None):
        text = self.entry.get().strip()
        if text and self.send(text): self.entry.delete(0, "end")

    def say(self, text, unread=True):
        self.answer.config(text=text if len(text) <= 400 else text[:400] + "…")
        if self.open: self.place()
        elif unread: self.button.config(bg="#ff9f43")  # رسالة لم ترها

    def hotkey(self):  # Ctrl+Alt+Space على Windows
        if os.name != "nt":
            return
        import ctypes
        down = all(ctypes.windll.user32.GetAsyncKeyState(k) & 0x8000 for k in (0x11, 0x12, 0x20))
        if down and not self.down:
            self.toggle()
        self.down = down
        self.dot.after(100, self.hotkey)
