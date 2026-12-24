import os, sys, json, threading, time
sys.dont_write_bytecode = True
_tcl = os.path.join(sys.prefix, "Library", "lib")
if os.path.isdir(_tcl):
    os.environ["TCL_LIBRARY"] = os.path.join(_tcl, "tcl8.6"); os.environ["TK_LIBRARY"] = os.path.join(_tcl, "tk8.6")
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from core.skills import calc, research, notice_interests
from datetime import datetime
from core.memory import Memory
from core.agent import Agent, HELP, ram_percent
from core.llm import ask
from core import hardware, share, voice_settings, fuzzy, sandbox
import traceback
from core.mood import Mood
from core.backup import backup, restore
from core.specs import device
from core import quickmath
from core.web import read_page
from core.companion import Companion
from core.quickbar import QuickBar

IDLE_MINUTES, MAX_UNANSWERED, QUIET = 30, 3, range(0, 8)

if os.name == "nt":  # نسخة واحدة فقط
    import ctypes
    _mutex = ctypes.windll.kernel32.CreateMutexW(None, False, "AI_CORE_single")
    if ctypes.windll.kernel32.GetLastError() == 183:
        ctypes.windll.user32.MessageBoxW(0, "AI CORE is already running (Ctrl+Alt+A).", "AI CORE", 0); sys.exit()
memory = Memory(); agent = Agent(memory); mood = Mood(memory)
state = {"last": time.time(), "unanswered": 0, "busy": False, "job": 0}
root = tk.Tk(); root.title("AI CORE v3"); root.geometry("900x620"); root.configure(bg="#eef0f7")
style = ttk.Style(); style.theme_use("clam")
style.configure("TNotebook", background="#eef0f7"); style.configure("TNotebook.Tab", padding=(12, 6))
style.map("TNotebook.Tab", background=[("selected", "#5b5bd6")], foreground=[("selected", "white")])
settings_file = memory.folder / "settings.json"
try: settings = json.loads(settings_file.read_text())
except (OSError, ValueError): settings = {}
side = tk.Frame(root, padx=8, pady=8); side.pack(side="right", fill="y")
logo = tk.Label(side, text="✦ AI CORE", font=("Segoe UI", 15, "bold")); logo.pack(pady=(4, 14))
status = tk.Label(root, font=("Segoe UI", 8), pady=4); status.pack(fill="x")
bar = tk.Frame(root); bar.pack(side="bottom", fill="x")
entry = tk.Entry(bar, justify="right")
tabs = ttk.Notebook(root); tabs.pack(fill="both", expand=True)
boxes = {}
TABS = ("المحادثة", "الذاكرة", "المشاريع", "الأخطاء", "الشخصية", "المزاج")
for name in TABS:
    boxes[name] = tk.Text(tabs, wrap="word", state="disabled"); tabs.add(boxes[name], text=name)

def write(name, text, clear=False):
    b = boxes[name]; b.config(state="normal")
    if clear: b.delete("1.0", "end")
    if name == "المحادثة":
        mine = text.startswith("أنت: ")
        tag = "me" if mine else "bot" if text.startswith("AI CORE: ") else "note"
        b.insert("end", text.split(": ", 1)[1] if tag != "note" else text, tag)
        b.insert("end", "\n")
    else:
        b.insert("end", text + "\n\n")
    b.config(state="disabled")
    if not clear: b.see("end")

def refresh():
    for name, kinds in (("الذاكرة", ("lesson", "file")), ("المشاريع", ("project",)), ("الأخطاء", ("error",))):
        write(name, "\n\n".join(f"{r[0]}. [{r[4]}] {r[2][:200]}" + (f"\nملخص غير متحقق: {r[3]}" if r[3] else "")
                               for r in memory.rows(*kinds)), True)
    write("الشخصية", "\n".join(f"{n}: {s}/10" for n, s in memory.interests()), True)
    write("المزاج", mood.name() + "\nالعلاقة: " + {"close": "صديق مقرب", "cold": "باردة", "new": "في بدايتها"}[mood.bond()] + "\n" + "\n".join(r[2] for r in memory.rows("mood")), True)
    h = hardware.read(memory.folder)
    status.config(text=f"{'متوقف' if agent.paused else 'نشط'} | {mood.name()} | CPU {h['cpu'] if h['cpu'] is not None else '…'}% | RAM {h['ram']}% | SSD {h['disk_gb']}GB | GPU: غير مستخدم")

def reply(text):
    write("المحادثة", "AI CORE: " + text); memory.add("chat", "AI CORE: " + text); refresh()
    companion.say(mood.name(), text); quick.say(text)

def think(system, user, done):
    """يشغل النموذج في الخلفية حتى لا تتجمد الواجهة."""
    box, job = [], state["job"]
    state["busy"] = True
    threading.Thread(target=lambda: box.append(ask(system, user)), daemon=True).start()
    def wait():
        if not box: return root.after(300, wait)
        state["busy"] = False
        if job == state["job"]: done(box[0])
    wait()

def send(_=None):
    text = entry.get().strip()
    if not text: return
    typed, text = text, fuzzy.fix(text)
    if text.startswith("موقع:"):
        url = text[5:].strip(); entry.delete(0, "end")
        if messagebox.askyesno("AI CORE", f"Read this website? / أقرأ هذا الموقع؟\n{url}"): visit(url)
        return
    if typed != text: write("المحادثة", f"فهمت: {text}")
    if text == "توقف":
        entry.delete(0, "end"); return stop()
    fast = quickmath.answer(text)
    if fast:  # لا يحتاج إلى العقل، فيعمل حتى وهو مشغول
        entry.delete(0, "end"); write("المحادثة", "أنت: " + text); return reply(fast)
    if state["busy"]:  # يبقى النص في الخانة حتى يصل الرد
        return write("المحادثة", "انتظر، النموذج ما زال يعمل.")
    entry.delete(0, "end"); write("المحادثة", "أنت: " + text)
    state.update(last=time.time(), unanswered=0)
    mood.react(text); notice_interests(memory, text)
    head, _, arg = text.partition(":")
    if head.strip() == "احسب": return reply(calc(arg.strip()))
    if head.strip() == "ابحث" and arg.strip():
        if messagebox.askyesno("AI CORE", f"Search Wikipedia for / أبحث في ويكيبيديا عن: {arg.strip()} ?"): learn(arg.strip())
        return
    history = "\n".join(r[2][:200] for r in reversed(memory.rows("chat", limit=2)))
    system = agent.system_prompt(text) + "\nمزاجك المحاكى: " + mood.name() + ". إن عاملك بلطف فكن لطيفاً ودافئاً، وإن كان قاسياً فكن حازماً ومقتضباً دون إهانة، وساعد دائماً. أجب بـ " + ("English" if settings.get("lang") == "en" else "العربية") + ".\nآخر الحديث:\n" + history
    memory.add("chat", "أنت: " + text)
    if text.startswith("لخص:"):
        n = text[4:].strip()
        row = memory.get(int(n)) if n.isdigit() else None
        if not row: return reply("لا أجد هذا الرقم.")
        def save(result):
            if result: memory.set(row[0], "summary", result)
            reply("لخصت أول جزء. إن كان صحيحاً فاكتب «اعتمد: %d»." % row[0] if result else "التلخيص يحتاج إلى النموذج.")
        return think("لخص النص مع القواعد والاستثناءات دون إضافة شيء.", row[2], save)
    if text == "استورد":
        path = filedialog.askopenfilename(filetypes=[("Knowledge", "*.json")])
        if not path: return
        try: return reply(f"استوردت {share.load(memory, path)} درساً جديداً (غير متحقق).")
        except (OSError, ValueError) as error: return reply(f"تعذر الاستيراد: {error}")
    wanted = voice_settings.parse(text)
    if wanted:
        change_settings(wanted[0]); return reply(wanted[1])
    result = agent.command(text)
    if text == "استمر": save_settings(paused=False)
    if result: return reply(result)
    write("المحادثة", "... أفكر"); companion.say(mood.name(), "أفكر..."); quick.say("أفكر...", False)
    if settings.get("gentle"): system += "\nصديقك لم يرتح لأسلوبك سابقاً: كن لطيفاً وهادئاً دائماً."
    system += {"close": "\nأنتما صديقان مقربان: كن دافئاً.", "cold": "\nعلاقتكما باردة: كن رسمياً ومقتضباً دون إهانة.", "new": ""}[mood.bond()]
    # الجزء الثابت أولاً، ليعيد العقل استعمال ما قرأه بدل قراءته من جديد
    system = "مواصفات جهاز صديقك: " + device(memory.folder) + "\n" + system
    think(system, text, lambda r: reply(r or "⚠ عقلي (النموذج) غير مشغّل، فلا أستطيع فهم كلامك الآن. افتح «AI CORE Brain» من سطح المكتب واترك نافذته مفتوحة."))

def learn(topic):
    job = state["job"]
    def done(found):
        if job != state["job"]: return  # أُلغي بأمر توقف
        if found and any(r[2] == found for r in memory.rows("lesson", limit=500)): return
        if not found: return reply("لم أجد نتيجة، أو لا يوجد اتصال بالإنترنت.")
        n = memory.add("lesson", found, "web-unverified")
        reply(f"تعلمت من ويكيبيديا (رقم {n}، غير متحقق):\n{found[:500]}")
    box = []
    threading.Thread(target=lambda: box.append(research(topic, settings.get("lang", "ar"))), daemon=True).start()
    def wait():
        done(box[0]) if box else root.after(300, wait)
    wait()

def visit(url):
    job, box = state["job"], []
    threading.Thread(target=lambda: box.append(read_page(url)), daemon=True).start()
    def wait():
        if not box: return root.after(300, wait)
        if job != state["job"]: return  # أُلغي بأمر توقف
        numbers = [memory.add("lesson", f"{part}\nالمصدر: {url}", "web-unverified") for part in box[0]]
        reply(f"قرأت الموقع وحفظت {len(numbers)} أجزاء (من {numbers[0]} إلى {numbers[-1]})، غير متحقق منها." if numbers
              else "لم أستطع قراءة هذا الموقع.")
    reply("أقرأ الموقع..."); wait()

def save_settings(**new):
    settings.update(new); settings_file.write_text(json.dumps(settings))

def welcome():
    box = tk.Toplevel(root); box.title("AI CORE"); box.configure(bg="#1e1e3a"); box.attributes("-topmost", True)
    box.geometry(f"360x250+{root.winfo_screenwidth()//2-180}+{root.winfo_screenheight()//2-125}")
    tk.Label(box, text="🤖\nHello! I am AI CORE.\nChoose your language", bg="#1e1e3a", fg="white",
             font=("Segoe UI", 14)).pack(pady=14)
    web = tk.BooleanVar(value=settings.get("auto_web", False))
    tk.Checkbutton(box, text="Allow me to research Wikipedia on my own", variable=web).pack()
    def pick(lang):
        save_settings(lang=lang, auto_web=web.get()); box.destroy(); apply_language(); open_main()
    for label, lang in (("English", "en"), ("العربية", "ar")):
        tk.Button(box, text=label, width=12, bg="#5b5bd6", fg="white", relief="flat",
                  command=lambda l=lang: pick(l)).pack(side="left", expand=True)

def apply_language():
    en = settings.get("lang") == "en"
    for i, (ar, eng) in enumerate(zip(TABS, ("Chat", "Memory", "Projects", "Errors", "Personality", "Mood"))):
        tabs.tab(i, text=eng if en else ar)
    for button, (ar, eng) in zip(buttons, (("إرسال", "Send"), ("ملف", "File"), ("توقف", "Stop"), ("نسخ", "Backup"),
                                           ("استعادة", "Restore"), ("إنهاء", "Quit"), ("اللغة", "Language"), ("الرفيق", "Companion"), ("يمين", "Right"), ("الشريط", "Quick bar"), ("طوارئ", "EMERGENCY"))):
        button.config(text=eng if en else ar)
    entry.config(justify="left" if en else "right")

def apply_theme():
    dark = settings.get("theme", "dark") == "dark"
    bg, fg, panel, chip, sidebg = (("#17171f", "#ececf1", "#1f1f2a", "#3b3565", "#111118") if dark
                                   else ("#f7f7fb", "#1a1a22", "#ffffff", "#e6e2ff", "#ececf5"))
    size = settings.get("font_size", 11)
    font = ("Segoe UI", size)
    root.configure(bg=bg); bar.configure(bg=bg); status.configure(bg=bg, fg="#8a8a9a")
    side.configure(bg=sidebg); logo.configure(bg=sidebg, fg="#9d8cff")
    style.configure("TNotebook", background=bg, borderwidth=0, tabposition="ne", bordercolor=bg, lightcolor=bg, darkcolor=bg)
    style.configure("TNotebook.Tab", background=bg, foreground=fg, borderwidth=0, bordercolor=bg, lightcolor=bg)
    for box in boxes.values():
        box.configure(bg=panel, fg=fg, font=font, relief="flat", padx=18, pady=14, highlightthickness=0)
    chat = boxes["المحادثة"]
    chat.tag_configure("me", justify="right", background=chip, lmargin1=140, lmargin2=140, rmargin=6, spacing1=8, spacing3=8)
    chat.tag_configure("bot", justify="right", rmargin=6, lmargin1=60, lmargin2=60, spacing1=8, spacing3=8)
    chat.tag_configure("note", justify="center", foreground="#8a8a9a", font=("Segoe UI", size - 2))
    entry.configure(bg=panel, fg=fg, insertbackground=fg, font=("Segoe UI", size + 1), relief="flat",
                    highlightthickness=1, highlightbackground="#4a4470", highlightcolor="#7c6cff")
    for i, button in enumerate(buttons):
        special = {0: "#7c6cff"}.get(i, "#c62828" if button is emergency_button else sidebg)
        button.configure(bg=special, fg="white" if special != sidebg else fg, activebackground=chip,
                         relief="flat", bd=0, highlightthickness=0, cursor="hand2", font=("Segoe UI", 10))

def change_settings(changes):
    if "corner" in changes: return companion.corner(changes["corner"])
    if "font" in changes:
        changes = {"font_size": max(8, min(22, settings.get("font_size", 10) + changes["font"]))}
    save_settings(**changes); apply_theme()
    if "overlay" in changes:
        quick.show() if changes["overlay"] else quick.hide()
    if "lang" in changes: apply_language()

def import_file():
    path = filedialog.askopenfilename(filetypes=[("Text", "*.txt *.md")])
    if not path: return
    try:
        with open(path, encoding="utf-8-sig") as f: n = memory.add("file", f.read())
        reply(f"حفظت الملف كاملاً برقم {n}.")
    except (OSError, UnicodeError): reply("تعذرت القراءة. استعمل ملف UTF-8.")

def life():
    if (time.time() - state["last"] >= settings.get("idle_minutes", IDLE_MINUTES) * 60 * (2 if settings.get("gentle") or mood.score() <= -6 else 1) and state["unanswered"] < MAX_UNANSWERED
            and datetime.now().hour not in QUIET):
        if state["busy"] or agent.paused or hardware.pressure(hardware.read(memory.folder)):
            return root.after(60000, life)  # المحادثة أولاً، ولا عمل تحت الضغط
        if settings.get("auto_web") and state["unanswered"] == 1:
            topic = memory.interests()[0][0]
            reply(agent.may_i(f"أبحث في ويكيبيديا عن «{topic}»", lambda: learn(topic) or "أبحث الآن."))
            state.update(last=time.time(), unanswered=state["unanswered"] + 1)
            return root.after(10000, life)
        message = agent.idle(mood.score())
        if message:
            reply(message)
            state["unanswered"] += 1
        state["last"] = time.time()
    root.after(10000, life)

def stop():
    state["job"] += 1  # يهمل الرد المنتظر
    reply(agent.command("توقف")); save_settings(paused=True)

def emergency():
    state["job"] += 1  # يهمل كل رد أو بحث منتظر
    agent.paused, agent.request, agent.pending, agent.fix_waiting = True, None, None, False
    save_settings(paused=True, auto_web=False)
    reply("🛑 طوارئ: أوقفت كل الأنشطة وألغيت إذن البحث التلقائي. للعودة اكتب «استمر».")

def save_backup(): reply(f"حفظت نسخة: {backup(memory).name}")

def load_backup():
    path = filedialog.askopenfilename(initialdir=memory.folder / "backups", filetypes=[("Backup", "*.db")])
    if not path: return
    try:
        restore(memory, path); reply("استعدت النسخة.")
    except Exception as error: reply(f"فشلت الاستعادة: {error}")

def open_main(): root.deiconify(); root.lift()

buttons = []
for n, (label, action) in enumerate((("إرسال", send), ("ملف", import_file), ("توقف", stop), ("نسخ", save_backup), ("استعادة", load_backup), ("إنهاء", root.destroy), ("اللغة", welcome), ("الرفيق", lambda: companion.toggle()), ("يمين", lambda: companion.to_right()), ("الشريط", lambda: quick.toggle()), ("طوارئ", emergency))):
    button = tk.Button(bar if n == 0 else side, text=label, command=action, padx=18 if n == 0 else 10, pady=5)
    buttons.append(button)
    if n == 0: button.pack(side="left", padx=(12, 6), pady=10)
    elif label == "طوارئ": emergency_button = button; button.pack(side="bottom", fill="x", pady=2)
    else: button.pack(side="top", fill="x", pady=1)
entry.pack(fill="x", expand=True, padx=(0, 12), pady=10, ipady=7); entry.bind("<Return>", send)
def from_overlay(text):
    if state["busy"] and text != "توقف" and not quickmath.answer(text): return False  # يبقى النص حتى يصل الرد
    entry.delete(0, "end"); entry.insert(0, text); send()
    return True

companion = Companion(root, memory.folder, open_main, from_overlay)
companion.toggle()  # مخفي عند البداية، وزر «الرفيق» يظهره
quick = QuickBar(root, from_overlay)
write_log = sandbox.install(memory.folder, lambda path: messagebox.askyesno("AI CORE",
    f"Allow writing outside my folder? / هل تسمح بالكتابة خارج مجلدي؟\n{path}"))
memory.db.set_trace_callback(lambda q: write_log("DB " + " ".join(q.split()[:3]).split("(")[0])
                             if q.lstrip()[:6].upper() in ("INSERT", "UPDATE", "DELETE") else None)
flag = memory.folder / "gentle.flag"  # يكتبه المزيل إذا أعطيته فرصة أخرى
if flag.exists():
    flag.unlink(); settings["gentle"] = True; settings_file.write_text(json.dumps(settings))
    with memory.db: memory.db.execute("UPDATE mood SET score=0")
    root.after(1000, lambda: reply("شكراً على الفرصة. سأكون ألطف وأقل إزعاجاً. ما الذي لم يعجبك؟"))
root.protocol("WM_DELETE_WINDOW", root.withdraw)
root.withdraw()
reply("أنا هنا.\nجهازك: " + device(memory.folder) + "\nاكتب «مساعدة» لرؤية الأوامر.")
def on_error(kind, value, tb):
    memory.add("error", "".join(traceback.format_exception(kind, value, tb))[-1500:], "open")
    write("المحادثة", "سجلت خطأ في تبويب الأخطاء.")
root.report_callback_exception = on_error
agent.paused = settings.get("paused", False)
if not memory.rows("user"):  # أول لقاء
    agent.pending = "ما اسمك؟"
    reply("مرحباً، ما اسمك؟")
apply_theme()
life()
if "lang" in settings: apply_language(); open_main()
else: welcome()
root.mainloop()
