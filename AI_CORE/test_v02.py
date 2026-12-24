import tempfile, unittest
from core.memory import Memory
from core.agent import Agent
from core.mood import Mood
from core import idle, hardware, share, voice_settings, fuzzy, quickmath, web

class V02(unittest.TestCase):
    def setUp(self): self.m = Memory(tempfile.mkdtemp()); self.a = Agent(self.m)
    def test_all_idle_activities(self):
        self.a.command("تعلم: س"); self.a.command("تعلم: س"); self.m.add("error", "URLError", "open")
        for name in idle.BASE: self.assertTrue(idle.run(self.a, 0, name))
        self.assertEqual(sum(r[4] == "duplicate" for r in self.m.rows("lesson")), 1)
        self.assertEqual(len(self.m.rows("lesson")), 2)
    def test_search_and_review(self):
        self.a.command("تعلم: المدرسة كبيرة"); self.m.set(1, "summary", "ملخص")
        self.assertEqual(self.m.search("مدرسه"), ["المدرسة كبيرة"])
        self.a.command("اعتمد: 1"); self.assertEqual(self.m.search("مدرسه"), ["ملخص"])
    def test_repair_needs_approval(self):
        self.a.command("اقترح"); self.a.command("اصنع: 1")
        game = self.m.folder / "games/game_1.html"; game.unlink()
        self.a.command("افحص"); self.assertFalse(game.exists())
        self.a.command("موافق"); self.assertTrue(game.exists())
    def test_one_insult_then_recovery(self):
        mood = Mood(self.m); mood.react("غبي"); self.assertIn("عادي", mood.name())
        mood.react("غبي"); mood.react("آسف"); mood.react("آسف"); self.assertIn("هدوءه", mood.name())
    def test_asks_before_acting(self):
        for answer, built in (("لا", 0), ("نعم", 1)):
            done = []
            self.a.may_i("أجرب", lambda: done.append(1) or "تم")
            self.assertEqual(done, [])
            self.a.command(answer); self.assertEqual(len(done), built)
    def test_first_meeting_and_share(self):
        self.a.pending = "ما اسمك؟"
        self.assertIsNone(self.a.command("مرحبا")); self.assertEqual(self.m.rows("user"), [])
        self.assertIsNone(self.a.command("اسمي سامي")); self.assertIn("سامي", self.m.rows("user")[0][2])
        self.a.command("تعلم: درس عام"); self.a.command("صدّر: 1,2")
        text = (self.m.folder / "knowledge.json").read_text(encoding="utf-8")
        self.assertIn("درس عام", text); self.assertNotIn("سامي", text)
        other = Memory(tempfile.mkdtemp())
        self.assertEqual(share.load(other, self.m.folder / "knowledge.json"), 1)
        self.assertEqual(share.load(other, self.m.folder / "knowledge.json"), 0)
    def test_settings_by_talking(self):
        for text, expected in (("غير التيم إلى أسود", {"theme": "dark"}), ("خلي اللون أبيض", {"theme": "light"}),
                               ("كبر الخط", {"font": 2}), ("راسلني كل 10 دقائق", {"idle_minutes": 10})):
            self.assertEqual(voice_settings.parse(text)[0], expected, text)
        for text in ("ما هو لون السماء الأسود في الليل", "تعلم: التيم أسود"):
            self.assertIsNone(voice_settings.parse(text), text)
    def test_typos(self):
        for typed, meant in (("توقق", "توقف"), ("اقتر", "اقترح"), ("تعلمم: كلام فيه خطاا", "تعلم: كلام فيه خطاا"), ("نعن", "نعن")):
            self.assertEqual(fuzzy.fix(typed), meant)
        self.assertEqual(voice_settings.parse("غير التييم الى اسوود")[0], {"theme": "dark"})
        self.assertIsNone(voice_settings.parse("كيف حالك اليوم"))
    def test_bond_grows_slowly(self):
        mood = Mood(self.m)
        for _ in range(20): mood.react("شكرا")
        self.assertEqual(mood.bond(), "new")
        for day in ("d1", "d2"):
            for _ in range(3): mood.grow(1, day)
        self.assertEqual((self.m.folder / "bond.txt").read_text(), "close")
        for day in ("d3", "d4", "d5", "d6", "d7"):
            for _ in range(3): mood.grow(-1, day)
        self.assertEqual(mood.bond(), "cold")
    def test_overlay_words(self):
        self.assertEqual(voice_settings.parse("فعل الشاشة الشفافة")[0], {"overlay": True})
        self.assertEqual(voice_settings.parse("الغي الشفافية")[0], {"overlay": False})
        self.assertEqual(voice_settings.parse("ضع نفسك في الزاوية العليا اليسرى")[0], {"corner": "tl"})
    def test_instant_math(self):
        for text in ("اهل كم تساوي 1X5", "كم تساوي ١×٥؟", "1x5"):
            self.assertTrue(quickmath.answer(text).endswith("= 5"), text)
        for text in ("مرحبا", "عمري 15", "اشرح 2+2 لي", "تعلم: 1+1=2"):
            self.assertIsNone(quickmath.answer(text), text)
    def test_web_page_to_lessons(self):
        parts = web.chunks("<script>bad()</script><p>" + "درس مفيد " * 100 + "</p>")
        self.assertGreater(len(parts), 1); self.assertTrue(all(len(p) <= 280 for p in parts))
        self.assertNotIn("bad", " ".join(parts)); self.assertEqual(web.read_page("file:///etc/passwd"), [])
    def test_pressure(self):
        self.assertTrue(hardware.pressure({"cpu": 10, "ram": 90, "disk_gb": 9}))
        self.assertFalse(hardware.pressure({"cpu": None, "ram": 40, "disk_gb": 9}))

unittest.main()
