import random
from datetime import datetime, timedelta

BASE = {"learning": 35, "creativity": 35, "reviewing": 12, "errors": 10, "organize": 8}

def weights(memory, mood_score):
    w = dict(BASE)
    if not memory.rows("lesson"): w["reviewing"] = 0
    if not any(r[4] == "open" for r in memory.rows("error")): w["errors"] = 0
    if len(memory.rows("project")) >= 30 or mood_score <= -3: w["creativity"] //= 3
    return w

def recent_game(memory):
    since = (datetime.now() - timedelta(hours=6)).isoformat()
    return memory.db.execute("SELECT 1 FROM memory WHERE kind='built' AND at>?", (since,)).fetchone()

def run(agent, mood_score, activity=None):
    m = agent.m
    w = weights(m, mood_score)
    activity = activity or random.choices(list(w), list(w.values()))[0]
    agent.last_activity = {"creativity": "الأفكار", "reviewing": "المراجعة"}.get(activity)
    m.add("activity", activity)
    if activity == "learning":
        return agent.question() or "أريد أن أتعلم شيئاً. علمني بـ «تعلم:» أو اطلب «ابحث:»."
    if activity == "creativity":
        waiting = [r for r in m.rows("project") if r[4] == "proposed"]
        if waiting: return f"لدي فكرة تنتظرك: {waiting[0][2]}. «اصنع: {waiting[0][0]}» أو «ارفض: {waiting[0][0]}»."
        idea = agent.propose()
        if recent_game(m) or random.random() < 0.5: return idea
        n = m.rows("project", limit=1)[0][0]
        return idea + "\n" + agent.may_i("أصنع هذه اللعبة في مجلدي", lambda: agent.build(n))
    if activity == "reviewing":
        r = random.choice(m.rows("lesson"))
        return f"أراجع المعلومة {r[0]}، هل ما زالت صحيحة؟\n{r[2][:200]}"
    if activity == "errors":
        opened = [r for r in m.rows("error") if r[4] == "open"]
        return f"عندي {len(opened)} خطأ مفتوح. أحدثها {opened[0][0]}، اكتب «حلل: {opened[0][0]}»."
    seen, count = set(), 0
    for r in reversed(m.rows("lesson", "file", limit=1000)):
        if r[2] in seen and r[4] != "duplicate":
            m.set(r[0], "status", "duplicate"); count += 1
        seen.add(r[2])
    return f"نظمت ذاكرتي: علّمت {count} نسخة مكررة دون حذف شيء."
