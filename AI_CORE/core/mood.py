import time

BAD = ("غبي", "أحمق", "احمق", "تافه", "فاشل", "اخرس", "stupid", "idiot", "useless", "shut up")
GOOD = ("شكرا", "شكراً", "أحسنت", "رائع", "ممتاز", "آسف", "اسف", "أعتذر", "thanks", "great", "sorry")

class Mood:
    """محاكاة للمزاج بنقاط من -10 إلى 10، وليست شعوراً حقيقياً."""
    def __init__(self, memory):
        self.m = memory
        memory.db.execute("CREATE TABLE IF NOT EXISTS mood(id INTEGER PRIMARY KEY CHECK(id=1), score INTEGER, at REAL)")
        with memory.db:
            memory.db.execute("INSERT OR IGNORE INTO mood VALUES(1,0,?)", (time.time(),))
            memory.db.execute("CREATE TABLE IF NOT EXISTS bond(id INTEGER PRIMARY KEY CHECK(id=1), score INTEGER, day TEXT, today INTEGER)")
            memory.db.execute("INSERT OR IGNORE INTO bond VALUES(1,0,'',0)")

    def score(self):
        score, at = self.m.db.execute("SELECT score,at FROM mood").fetchone()
        calm = int((time.time() - at) // 600)  # نقطة كل 10 دقائق نحو الهدوء
        return max(0, score - calm) if score > 0 else min(0, score + calm)

    def react(self, text):
        t, old, before = text.lower(), self.score(), self.name()
        delta = -2 if any(w in t for w in BAD) else 1 if any(w in t for w in GOOD) else 0
        if delta:
            self.grow(1 if delta > 0 else -1)
            with self.m.db:
                self.m.db.execute("UPDATE mood SET score=?, at=?", (max(-10, min(10, old + delta)), time.time()))
            if self.name() != before:
                self.m.add("mood", f"{before} ← {self.name()}")

    def grow(self, step, day=None):
        """العلاقة تتغير 3 نقاط على الأكثر في اليوم، فلا تتكون من جلسة واحدة."""
        day = day or time.strftime("%Y-%m-%d")
        score, last, today = self.m.db.execute("SELECT score,day,today FROM bond").fetchone()
        today = today if last == day else 0
        if abs(today + step) <= 3:
            score, today = max(-20, min(20, score + step)), today + step
            with self.m.db:
                self.m.db.execute("UPDATE bond SET score=?,day=?,today=?", (score, day, today))
        (self.m.folder / "bond.txt").write_text(self.bond(), encoding="ascii")

    def bond(self):
        s = self.m.db.execute("SELECT score FROM bond").fetchone()[0]
        return "close" if s >= 8 else "cold" if s <= -6 else "new"

    def was_low(self):
        last = self.m.rows("mood", limit=1)
        return bool(last) and any(x in last[0][2] for x in ("منزعج", "غاضب", "هدوءه"))

    def name(self):
        s = self.score()
        return ("😊 سعيد" if s >= 3 else "😠 غاضب" if s <= -6 else "😟 منزعج" if s <= -3
                else "😌 يستعيد هدوءه" if s < 0 and self.was_low() else "😐 عادي")
