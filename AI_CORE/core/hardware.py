import ctypes, os, shutil, time
from .agent import ram_percent

_last = None

def cpu_percent():
    """استهلاك المعالج منذ آخر قياس (Windows فقط)، وإلا None."""
    global _last
    if os.name != "nt": return None
    t = [ctypes.c_ulonglong() for _ in range(3)]  # idle, kernel (يشمل idle), user
    ctypes.windll.kernel32.GetSystemTimes(*[ctypes.byref(x) for x in t])
    now = (t[0].value, t[1].value + t[2].value)
    old, _last = _last, now
    if not old or now[1] == old[1]: return None
    return round(100 * (1 - (now[0] - old[0]) / (now[1] - old[1])))

def read(folder):
    return {"cpu": cpu_percent(), "ram": ram_percent(), "disk_gb": round(shutil.disk_usage(folder).free / 2**30, 1)}

def pressure(h):
    return h["ram"] > 80 or (h["cpu"] or 0) > 60 or h["disk_gb"] < 1
