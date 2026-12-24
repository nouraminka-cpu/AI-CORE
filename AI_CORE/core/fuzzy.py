from difflib import get_close_matches
from .memory import norm

# «نعم» و«موافق» ليستا هنا عمداً: الموافقة يجب أن تُكتب صحيحة
SINGLE = ("توقف", "استمر", "اقترح", "اسألني", "مساعدة", "تخطي", "استورد", "افحص", "أحسنت", "أخطأت")
HEADS = ("تعلم", "درس", "ابحث", "احسب", "اصنع", "ارفض", "لخص", "أصل", "خطأ", "صدّر", "اعتمد", "حلل", "chatgpt", "claude")

def closest(word, choices, cutoff=0.72):
    table = {norm(c): c for c in choices}
    found = get_close_matches(norm(word), list(table), n=1, cutoff=cutoff) if len(word) > 2 else []
    return table[found[0]] if found else word

def fix(text):
    """يصحح كلمة الأمر فقط، ولا يغير المحتوى بعد النقطتين."""
    head, colon, rest = text.partition(":")
    if colon: return closest(head.strip(), HEADS) + ":" + rest
    return closest(text, SINGLE) if len(text.split()) == 1 else text
