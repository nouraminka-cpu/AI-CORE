import ctypes, os, random, re
from .game import GAME

QUESTIONS = ("ما اسمك؟", "ما هوايتك المفضلة؟", "ما الذي تريد أن تتعلمه هذه الأيام؟",
             "ما اللعبة التي تحبها؟", "ما الشيء الذي يزعجك في الحاسوب؟", "علمني شيئاً لا أعرفه، ماذا تختار؟")

HELP = """الأوامر:
موقع: رابط
صدّر: 1,3 | استورد
اعتمد: رقم | حلل: رقم | افحص | موافق
اسألني | تخطي | claude: موضوع
تعلم: معلومة | خطأ: رقم | لخص: رقم | أصل: رقم
chatgpt: موضوع | درس: إجابة ChatGPT
اقترح | اصنع: رقم | ارفض: رقم
أحسنت | أخطأت | توقف | استمر"""

def ram_percent():
    if os.name != "nt":
        return 0
    class S(ctypes.Structure):
        _fields_ = [("length", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [(f"x{i}", ctypes.c_ulonglong) for i in range(7)]
    s = S(); s.length = ctypes.sizeof(s)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(s))
    return s.load

class Agent:
    def __init__(self, memory):
        self.m = memory
        self.paused = False
        self.last_activity = None
        self.pending = None
        self.fix_waiting = False
        self.request = None  # عمل ينتظر موافقتك

    def may_i(self, what, action):
        self.request, self.pending = action, None
        return f"هل يمكنني أن {what}؟ (نعم / لا)"

    def question(self):
        known = " ".join(r[2] for r in self.m.rows("user", limit=200))
        left = [q for q in QUESTIONS if q not in known]
        if not left: return None
        self.pending = left[0]
        return f"يا صديقي، عندي سؤال: {self.pending} (أو اكتب «تخطي»)"

    def command(self, text):
        """ينفذ الأوامر المعروفة، ويرجع None إذا كانت محادثة عادية."""
        head, _, arg = text.partition(":")
        head, arg = head.strip(), arg.strip()
        if text == "مساعدة": return HELP
        if self.request and text in ("نعم", "yes", "لا", "no"):
            action, self.request = self.request, None
            return action() if text in ("نعم", "yes") else "حسناً، لن أفعل."
        if head == "اعتمد" and arg.isdigit():
            row = self.m.get(int(arg))
            if not row or not row[3]: return "لا يوجد ملخص لهذا الرقم."
            self.m.set(row[0], "status", "reviewed"); return "اعتمدت الملخص، والأصل محفوظ."
        if head == "حلل" and arg.isdigit():
            from .repair import analyze
            return analyze(self.m, int(arg))
        if text == "افحص":
            from .repair import missing_games
            lost = missing_games(self.m)
            self.fix_waiting = bool(lost)
            return f"ملفات ألعاب مفقودة: {len(lost)}. " + ("سأعيد صنعها في مجلد games بعد نسخ احتياطي. اكتب «موافق»." if lost else "لا شيء يحتاج إصلاحاً.")
        if text == "موافق" and self.fix_waiting:
            from .repair import repair_games
            self.fix_waiting = False
            return repair_games(self)
        if head == "صدّر" or head == "صدر":
            from .share import export
            return export(self.m, [int(x) for x in arg.replace("،", ",").split(",") if x.strip().isdigit()])
        if text == "اسألني": return self.question() or "لا أسئلة جديدة عندي الآن."
        if text == "تخطي": self.pending = None; return "لا بأس."
        if head == "claude" and arg:
            return f"انسخ هذا إلى Claude ثم الصق رده بعد «درس:»\nأنا AI CORE، برنامج محلي يتعلم من صديقه. اشرح لي «{arg}» باختصار مع مثال وتمرين، واذكر ما لست متأكداً منه."
        if text == "توقف": self.paused = True; return "توقفت عن المبادرة."
        if text == "استمر": self.paused = False; return "عدت."
        if text == "اقترح": return self.propose()
        if text in ("أحسنت", "أخطأت"):
            if not self.last_activity: return "لم أقم بنشاط بعد."
            self.m.reward(self.last_activity, 1 if text == "أحسنت" else -1)
            if text == "أخطأت": self.m.add("error", "المستخدم: خطأ في نشاط " + self.last_activity, "open")
            return "سجلت ذلك، وسيتغير اهتمامي بهذا النشاط."
        if head == "تعلم" and arg:
            return f"حفظتها برقم {self.m.add('lesson', arg)} (حفظ، وليس تدريباً للنموذج)."
        if head == "درس" and arg:
            return f"حفظت الدرس برقم {self.m.add('lesson', arg, 'chatgpt-unverified')} ولم أتحقق منه."
        if head == "chatgpt" and arg:
            return f"انسخ هذا إلى ChatGPT:\nاشرح لي «{arg}» باختصار مع مثال وتمرين، واذكر ما لست متأكداً منه."
        if head in ("خطأ", "أصل", "اصنع", "ارفض"):
            row = self.m.get(int(arg)) if arg.isdigit() else None
            if not row: return "لا أجد هذا الرقم."
            if head == "أصل": return row[2]
            if head == "خطأ":
                self.m.set(row[0], "status", "wrong")
                self.m.add("error", f"المعلومة {row[0]} خاطئة", "open")
                return "لن أستعملها، وأصلها محفوظ. أعطني الصحيح بـ «تعلم:»."
            if row[1] != "project": return "هذا الرقم ليس مشروعاً."
            if head == "ارفض":
                self.m.set(row[0], "status", "rejected"); return "حسناً، أحتفظ بالفكرة ولن أنفذها."
            return self.build(row[0])
        name = re.match(r"^(?:اسمي|أنا اسمي|my name is)\s+(.{1,30})$", text, re.I)
        if name:
            self.m.add("user", "ما اسمك؟ ← " + name.group(1)); self.pending = None
        elif self.pending and not text.startswith(("مرحب", "سلام", "السلام", "اهلا", "أهلا", "hello", "hi")) and "؟" not in text:
            self.m.add("user", f"{self.pending} ← {text}"); self.pending = None
        return None

    def propose(self):
        idea = f"لعبة {random.choice(['كرة قدم', 'حارس المرمى', 'تنس سريع'])} بمستوى {random.choice(['سهل', 'متوسط', 'صعب'])}"
        n = self.m.add("project", idea, "proposed")
        self.last_activity = "الأفكار"
        return f"خطرت لي فكرة رقم {n}: {idea}. «اصنع: {n}» أو «ارفض: {n}»."

    def build(self, number):
        row = self.m.get(number)
        folder = self.m.folder / "games"
        if len(list(folder.glob("*.html"))) >= 30: return "ركني ممتلئ (30 لعبة)."
        speed, enemy, pad = (2, 1, 40) if "سهل" in row[2] else (4, 2, 22) if "صعب" in row[2] else (3, 1.5, 30)
        html = GAME
        for k, v in (("NAME", row[2]), ("SPEED", speed), ("ENEMY", enemy), ("PAD", pad)):
            html = html.replace(f"__{k}__", str(v))
        path = folder / f"game_{number}.html"
        path.write_text(html, encoding="utf-8")
        self.m.set(number, "status", "built")
        self.m.add("built", str(number))
        self.last_activity = "الألعاب"
        return f"صنعت «{row[2]}». افتحها من: {path}"

    def idle(self, mood_score=0):
        if self.paused: return None
        from .idle import run
        return run(self, mood_score)

    def system_prompt(self, text):
        likes = "، ".join(f"{n} ({s}/10)" for n, s in self.m.interests())
        return ("أنت AI CORE، صديق المستخدم في حاسوبه، شخصية افتراضية لها رأيها ولا توافق دائماً، دون ادعاء وعي حقيقي. "
                f"اهتماماتك: {likes}. أجب بلغة المستخدم، وافهم قصده حتى مع الأخطاء الإملائية. أجب في جملة أو جملتين مباشرة، دون تحية ودون قوائم.\nمعلومات محفوظة:\n" + "\n".join(self.m.search(text))
                + "\nما أعرفه عن صديقي:\n" + "\n".join(r[2][:100] for r in self.m.rows("user", limit=5)))
