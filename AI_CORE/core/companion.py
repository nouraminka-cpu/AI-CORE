import json, os, tkinter as tk

class Companion:
    """نافذة صغيرة فوق التطبيقات: ترى فيها رده وتكتب له. اسحبها من النص."""
    def __init__(self, root, folder, open_main, send):
        self.file, self.send = folder / "companion.json", send
        self.w = w = tk.Toplevel(root)
        w.overrideredirect(True); w.attributes("-topmost", True); w.configure(bg="#222233")
        self.label = tk.Label(w, width=36, wraplength=250, justify="right", anchor="e", bg="#222233", fg="white", padx=10, pady=8)
        self.label.pack(fill="x")
        self.entry = tk.Entry(w, justify="right", bg="#33334d", fg="white", insertbackground="white", relief="flat")
        self.entry.bind("<Return>", self.submit)
        self.entry.bind("<Button-1>", lambda e: self.entry.focus_force())
        self.label.bind("<Button-1>", lambda e: setattr(self, "start", (e.x, e.y)))
        self.label.bind("<B1-Motion>", lambda e: w.geometry(f"+{e.x_root - self.start[0]}+{e.y_root - self.start[1]}"))
        self.label.bind("<ButtonRelease-1>", lambda e: self.save())
        self.label.bind("<Double-Button-1>", lambda e: open_main())
        self.label.bind("<Button-3>", lambda e: self.toggle())
        try:
            x, y = json.loads(self.file.read_text())
            w.geometry(f"+{x}+{y}")
        except (OSError, ValueError):
            self.corner("br")
        self.visible, self.down = True, False
        self.hotkey()

    def save(self):
        self.file.write_text(json.dumps([self.w.winfo_x(), self.w.winfo_y()]))

    def overlay(self, on):
        """شفافية مع خانة كتابة."""
        self.w.attributes("-alpha", 0.78 if on else 1.0)
        if on: self.entry.pack(fill="x", padx=8, pady=(0, 8))
        else: self.entry.pack_forget()

    def corner(self, where):  # br, bl, tr, tl
        self.w.update_idletasks()
        x = 10 if where[1] == "l" else self.w.winfo_screenwidth() - max(self.w.winfo_reqwidth(), 280) - 10
        y = 10 if where[0] == "t" else self.w.winfo_screenheight() - max(self.w.winfo_reqheight(), 190) - 60
        self.w.geometry(f"+{x}+{y}"); self.file.write_text(json.dumps([x, y]))

    def submit(self, _=None):
        text = self.entry.get().strip()
        if text and self.send(text): self.entry.delete(0, "end")

    def say(self, mood, text=""):
        short = text if len(text) <= 260 else text[:260] + "… (انقر مرتين للباقي)"
        self.label.config(text=f"AI CORE | {mood}\n{short}")

    def toggle(self):
        self.visible = not self.visible
        self.w.deiconify() if self.visible else self.w.withdraw()

    def hotkey(self):  # Ctrl+Alt+A على Windows
        if os.name != "nt":
            return
        import ctypes
        down = all(ctypes.windll.user32.GetAsyncKeyState(k) & 0x8000 for k in (0x11, 0x12, 0x41))
        if down and not self.down:
            self.toggle()
        self.down = down
        self.w.after(100, self.hotkey)
