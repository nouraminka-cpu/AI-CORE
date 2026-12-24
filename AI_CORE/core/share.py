import json

def export(memory, numbers):
    """يصدر الدروس التي اخترتها فقط، دون اسمك أو محادثاتك."""
    rows = [memory.get(n) for n in numbers]
    texts = [r[2] for r in rows if r and r[1] == "lesson" and r[4] not in ("wrong", "duplicate")]
    if not texts: return "لا توجد دروس صالحة بهذه الأرقام."
    path = memory.folder / "knowledge.json"
    path.write_text(json.dumps(texts, ensure_ascii=False, indent=1), encoding="utf-8")
    return f"صدرت {len(texts)} درساً إلى {path}\nراجع الملف قبل إرساله."

def load(memory, path):
    with open(path, encoding="utf-8-sig") as f: texts = json.load(f)
    if not isinstance(texts, list) or not all(isinstance(t, str) for t in texts): raise ValueError("ملف غير صالح")
    known = {r[2] for r in memory.rows("lesson", limit=5000)}
    new = [t for t in dict.fromkeys(texts) if t not in known]
    for t in new: memory.add("lesson", t, "shared-unverified")
    return len(new)
