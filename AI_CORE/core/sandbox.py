"""حماية داخلية بواسطة audit hook في Python. ليست عزلاً على مستوى نظام التشغيل."""
import os, sys, threading, time

WRITE_EVENTS = ("os.remove", "os.rename", "os.rmdir", "os.mkdir", "os.chmod", "os.truncate", "shutil.rmtree")
COMMANDS = ("subprocess.Popen", "os.system", "os.startfile", "os.exec", "os.spawn", "os.posix_spawn",
            "winreg.CreateKey", "winreg.SetValue", "winreg.DeleteKey", "winreg.DeleteValue")

def real(path):
    return os.path.normcase(os.path.realpath(os.fsdecode(path)))

def inside(path, folder):
    try: return os.path.commonpath([real(path), real(folder)]) == real(folder)
    except ValueError: return False

def install(folder, approve):
    log_path = os.path.join(real(folder), "writes.log")
    local = threading.local()

    def log(line):
        big = os.path.exists(log_path) and os.path.getsize(log_path) > 1_000_000
        with open(log_path, "w" if big else "a", encoding="utf-8") as f:
            f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} {line}\n")

    def check(event, path):
        if inside(path, folder):
            if real(path) != log_path: log(f"ALLOW {event} {path}")
            return
        windows = os.environ.get("SystemRoot")
        if not (windows and inside(path, windows)) and threading.current_thread() is threading.main_thread() \
                and approve(os.fsdecode(path)):
            log(f"APPROVED {event} {path}"); return
        log(f"DENY {event} {path}")
        raise PermissionError(f"AI CORE sandbox: {path}")

    def hook(event, args):
        if getattr(local, "busy", False): return
        local.busy = True
        try:
            if event in COMMANDS:
                log(f"DENY {event}"); raise PermissionError("AI CORE sandbox: external commands are blocked")
            if event == "open" and not isinstance(args[0], int):
                mode, flags = args[1] or "", args[2] or 0
                if set(mode) & set("wax+") or flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND):
                    check(event, args[0])
            elif event in WRITE_EVENTS:
                for p in args[:2 if event == "os.rename" else 1]: check(event, p)
            elif event == "sqlite3.connect" and not str(args[0]).endswith("mode=ro"):
                check(event, args[0])
        finally:
            local.busy = False

    sys.addaudithook(hook)
    return log
