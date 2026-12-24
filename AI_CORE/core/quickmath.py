import re
from .skills import calc

def answer(text):
    """يحسب أسئلة مثل «كم تساوي 1X5» فوراً دون العقل، وإلا يرجع None."""
    t = text.translate(str.maketrans("٠١٢٣٤٥٦٧٨٩×÷", "0123456789*/"))
    t = re.sub(r"(?<=\d)\s*[xX]\s*(?=\d)", "*", t)
    t = re.sub(r"^\s*(?:(?:هل|اهل|احسب|كم|ما|هو|تساوي|يساوي|ناتج|what is|what's)\b[\s:]*)+", "", t, flags=re.I)
    t = t.strip(" =?؟")
    if not re.fullmatch(r"[\d\s.+\-*/()]+", t) or not re.search(r"\d\s*\)*\s*[+\-*/]\s*\(*\s*-?\d", t):
        return None
    result = calc(t)
    return f"{t} {result}" if result.startswith("=") else None
