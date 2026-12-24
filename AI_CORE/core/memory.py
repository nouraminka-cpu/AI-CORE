import sqlite3
from datetime import datetime
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"

def norm(t):
    """توحيد الحروف العربية لتحسين البحث."""
    for a, b in (("أ", "ا"), ("إ", "ا"), ("آ", "ا"), ("ة", "ه"), ("ى", "ي"), ("ـ", "")):
        t = t.replace(a, b)
    return " ".join(w[2:] if w.startswith("ال") and len(w) > 4 else w for w in t.lower().split())

class Memory:
    def __init__(self, folder=DATA):
        self.folder = Path(folder)
        (self.folder / "games").mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(self.folder / "memory.db")
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS memory(id INTEGER PRIMARY KEY, at TEXT, kind TEXT, text TEXT, summary TEXT, status TEXT);
        CREATE TABLE IF NOT EXISTS interests(name TEXT PRIMARY KEY, score INTEGER);
        INSERT OR IGNORE INTO interests VALUES('الألعاب',5),('المراجعة',3),('الأفكار',4);""")

    def add(self, kind, text, status=""):
        with self.db:
            return self.db.execute("INSERT INTO memory(at,kind,text,summary,status) VALUES(?,?,?,'',?)",
                (datetime.now().isoformat(timespec="seconds"), kind, text, status)).lastrowid

    def get(self, number):
        return self.db.execute("SELECT id,kind,text,summary,status FROM memory WHERE id=?", (number,)).fetchone()

    def set(self, number, field, value):
        assert field in ("summary", "status")
        with self.db:
            self.db.execute(f"UPDATE memory SET {field}=? WHERE id=?", (value, number))

    def rows(self, *kinds, limit=50):
        marks = ",".join("?" * len(kinds))
        return self.db.execute(f"SELECT id,kind,text,summary,status FROM memory WHERE kind IN ({marks}) ORDER BY id DESC LIMIT ?",
            (*kinds, limit)).fetchall()

    def search(self, query, limit=3):
        words = [w for w in (v.strip("؟?.,!،؛:") for v in norm(query).split()) if len(w) > 2][:6]
        scored = []
        for r in self.rows("lesson", "file", limit=500):
            if r[4] in ("wrong", "duplicate"):
                continue
            score = sum(w in norm(r[2]) for w in words)
            if score:
                scored.append((score, r[0], (r[3] if r[4] == "reviewed" else r[2])[:300]))
        return [t for _, _, t in sorted(scored, reverse=True)[:limit]]

    def interests(self):
        return self.db.execute("SELECT name,score FROM interests ORDER BY score DESC").fetchall()

    def reward(self, name, delta):
        with self.db:
            self.db.execute("UPDATE interests SET score=max(1,min(10,score+?)) WHERE name=?", (delta, name))
