import ast, json, operator, urllib.parse, urllib.request

OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv, ast.USub: operator.neg}
TOPICS = {"كرة القدم": ("كرة", "football"), "البرمجة": ("برمج", "كود", "code", "python"),
          "الرياضيات": ("معادل", "رياضيات", "math"), "الألعاب": ("لعبة", "ألعاب", "game")}

def calc(text):
    """حاسبة آمنة: أرقام و + - * / وأقواس فقط."""
    def ev(n):
        if isinstance(n, ast.Constant) and type(n.value) in (int, float): return n.value
        if isinstance(n, ast.BinOp): return OPS[type(n.op)](ev(n.left), ev(n.right))
        if isinstance(n, ast.UnaryOp): return OPS[type(n.op)](ev(n.operand))
        raise ValueError
    try: return f"= {ev(ast.parse(text[:100], mode='eval').body)}"
    except Exception: return "لا أستطيع حساب هذا."

def research(topic, lang):
    """مقدمة أول مقال مطابق في ويكيبيديا، مع رابطه. ترجع None عند الفشل."""
    lang = 'ar' if any('\u0600' <= c <= '\u06ff' for c in topic) else lang
    q = urllib.parse.urlencode({"action": "query", "format": "json", "generator": "search", "gsrsearch": topic,
        "gsrlimit": 1, "prop": "extracts|info", "exintro": 1, "explaintext": 1, "inprop": "url"})
    try:
        req = urllib.request.Request(f"https://{lang}.wikipedia.org/w/api.php?{q}", headers={"User-Agent": "AI-CORE/0.3"})
        with urllib.request.urlopen(req, timeout=30) as r:
            page = next(iter(json.load(r)["query"]["pages"].values()))
        return f"{page['title']}: {page['extract'][:2000]}\nالمصدر: {page['fullurl']}" if page.get("extract") else None
    except Exception:
        return None

def notice_interests(memory, text):
    for name, words in TOPICS.items():
        if any(w in text.lower() for w in words):
            with memory.db:
                memory.db.execute("INSERT OR IGNORE INTO interests VALUES(?,1)", (name,))
            memory.reward(name, 1)
