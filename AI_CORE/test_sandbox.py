import subprocess, sys, tempfile, textwrap, unittest
from pathlib import Path

CHILD = textwrap.dedent('''
    import os, sys, sqlite3, subprocess
    from core import sandbox
    data, out = sys.argv[1], sys.argv[2]
    answers = [False, True]
    sandbox.install(data, lambda p: answers.pop(0))
    def blocked(f):
        try: f(); return False
        except PermissionError: return True
    open(data + "/a.txt", "w").close()
    assert blocked(lambda: open(out + "/b.txt", "w"))
    open(out + "/c.txt", "w").close()          # بعد الموافقة
    assert blocked(lambda: os.system("echo x"))
    assert blocked(lambda: subprocess.Popen(["echo"]))
    answers.extend([False, False, False])
    assert blocked(lambda: os.remove(out + "/c.txt"))
    assert blocked(lambda: sqlite3.connect(out + "/d.db"))
    assert blocked(lambda: open(data + "/../e.txt", "w"))
    print("OK")
''')

class Sandbox(unittest.TestCase):
    def test_real_hook(self):
        data, out = tempfile.mkdtemp(), tempfile.mkdtemp()
        r = subprocess.run([sys.executable, "-B", "-c", CHILD, data, out], capture_output=True, text=True)
        self.assertIn("OK", r.stdout, r.stderr)
        self.assertFalse(Path(out, "b.txt").exists())
        log = Path(data, "writes.log").read_text(encoding="utf-8")
        for word in ("ALLOW", "DENY", "APPROVED"): self.assertIn(word, log)

unittest.main()
