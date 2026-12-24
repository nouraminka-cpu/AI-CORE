import ctypes, os, shutil, sys

def device(folder):
    """يقرأ مواصفات الجهاز للعرض فقط، ولا يغير شيئاً."""
    cpu, gpu, ram = os.environ.get("PROCESSOR_IDENTIFIER", "غير معروف"), "غير معروف", "غير معروف"
    if os.name == "nt":
        import winreg
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"HARDWARE\DESCRIPTION\System\CentralProcessor\0") as k:
                cpu = winreg.QueryValueEx(k, "ProcessorNameString")[0].strip()
        except OSError: pass
        class DD(ctypes.Structure):
            _fields_ = [("cb", ctypes.c_ulong), ("name", ctypes.c_wchar * 32), ("text", ctypes.c_wchar * 128),
                        ("flags", ctypes.c_ulong), ("id", ctypes.c_wchar * 128), ("key", ctypes.c_wchar * 128)]
        d = DD(); d.cb = ctypes.sizeof(d)
        if ctypes.windll.user32.EnumDisplayDevicesW(None, 0, ctypes.byref(d), 0): gpu = d.text
        kb = ctypes.c_ulonglong()
        if ctypes.windll.kernel32.GetPhysicallyInstalledSystemMemory(ctypes.byref(kb)): ram = f"{kb.value / 2**20:.0f}GB"
    system = f"Windows {sys.getwindowsversion().major} (build {sys.getwindowsversion().build})" if os.name == "nt" else sys.platform
    disk = shutil.disk_usage(folder)
    return (f"النظام: {system} | المعالج: {cpu} | RAM: {ram} | كرت الشاشة: {gpu} | "
            f"القرص: {disk.free / 2**30:.0f}GB فارغة من {disk.total / 2**30:.0f}GB")
