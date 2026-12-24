import sqlite3
from pathlib import Path
from datetime import datetime

def backup(memory):
    folder = memory.folder / "backups"
    folder.mkdir(exist_ok=True)
    path = folder / f"memory_{datetime.now():%Y%m%d_%H%M%S_%f}.db"
    copy = sqlite3.connect(path)
    memory.db.backup(copy)
    copy.close()
    return path

def restore(memory, path):
    source = sqlite3.connect(Path(path).resolve().as_uri() + "?mode=ro", uri=True)
    try:
        source.execute("SELECT id FROM memory LIMIT 1")  # يرفض الملف غير الصالح
        backup(memory)  # نسخة أمان قبل الاستعادة
        source.backup(memory.db)
    finally:
        source.close()
