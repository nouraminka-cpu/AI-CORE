from .backup import backup

CAUSES = (("URLError", "النموذج أو الإنترنت غير متصل."), ("PermissionError", "لا توجد صلاحية على الملف."),
          ("OperationalError", "قاعدة البيانات مشغولة أو القرص ممتلئ."), ("UnicodeError", "ترميز الملف ليس UTF-8."),
          ("MemoryError", "الذاكرة RAM غير كافية."))

def analyze(memory, number):
    row = memory.get(number)
    if not row or row[1] != "error": return "هذا ليس رقم خطأ."
    cause = next((c for k, c in CAUSES if k in row[2]), "سبب غير معروف، انسخ الخطأ إلى Claude.")
    return f"{row[2][-500:]}\nالسبب المحتمل: {cause}\nلن أعدل ملفاتي الأساسية بنفسي."

def missing_games(memory):
    return [r for r in memory.rows("project", limit=100)
            if r[4] == "built" and not (memory.folder / "games" / f"game_{r[0]}.html").exists()]

def repair_games(agent):
    """يعيد صنع ملفات الألعاب المفقودة بعد موافقة المستخدم."""
    lost = missing_games(agent.m)
    backup(agent.m)
    for r in lost: agent.build(r[0])
    left = len(missing_games(agent.m))
    return f"أعدت {len(lost) - left} ملف، وبقي {left}."
