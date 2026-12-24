import re
from .memory import norm
from .fuzzy import closest

def parse(text):
    """يفهم طلب تغيير الإعدادات من الكلام المكتوب. يرجع (التغييرات، الرد) أو None."""
    if ":" in text: return None  # أوامر مثل «تعلم:» ليست طلب إعدادات
    plain = norm(text)
    if len(plain.split()) <= 6:
        if "شفاف" in plain:
            off = any(w in plain for w in ("الغ", "اوقف", "بدون", "اطفئ", "عطل"))
            return {"overlay": not off}, "أطفأت الشاشة الشفافة." if off else "فعلت الشاشة الشفافة، اكتب لي في خانتها."
        if "زاويه" in plain:
            where = ("t" if any(w in plain for w in ("فوق", "عليا", "اعلي")) else "b") + ("l" if any(w in plain for w in ("يسار", "يسري")) else "r")
            return {"corner": where}, "انتقلت إلى الزاوية."
    t = norm(text.replace("ّ", ""))
    vocab = ("غير", "خلي", "اجعل", "بدل", "تيم", "لون", "مظهر", "خلفيه", "اسود", "ابيض", "داكن", "فاتح", "الخط", "اكبر", "اصغر",
             "لغه", "عربيه", "انجليزيه", "theme", "dark", "white", "black", "light")
    if len(t.split()) <= 6:
        t = " ".join(closest(w, vocab, 0.74) for w in t.split())
    words = set(t.split())
    has = lambda *w: any(x in words for x in w)
    order = has("غير", "خلي", "اجعل", "بدل", "حول", "change", "make", "set", "دير", "رد")
    if has("تيم", "ثيم", "theme", "لون", "مظهر", "خلفيه") and (order or len(words) <= 3):
        if has("اسود", "داكن", "ليلي", "dark", "black"): return {"theme": "dark"}, "غيرت المظهر إلى الأسود."
        if has("ابيض", "فاتح", "light", "white"): return {"theme": "light"}, "غيرت المظهر إلى الأبيض."
    if has("خط", "الخط", "font") and len(words) <= 5:
        if has("كبر", "اكبر", "bigger"): return {"font": +2}, "كبرت الخط."
        if has("صغر", "اصغر", "smaller"): return {"font": -2}, "صغرت الخط."
    if order and has("لغه", "language"):
        if has("انجليزيه", "انكليزيه", "english"): return {"lang": "en"}, "Interface is now English."
        if has("عربيه", "arabic"): return {"lang": "ar"}, "صارت الواجهة بالعربية."
    m = re.search(r"(?:كلمني|راسلني) كل (\d+) (?:دقيق|دقائق)", t)
    if m:
        n = max(5, min(600, int(m.group(1))))
        return {"idle_minutes": n}, f"سأبادر بعد {n} دقيقة من الصمت."
    return None
