import tempfile, unittest
from core.memory import Memory
from core.agent import Agent
from core.mood import Mood
from core.backup import backup, restore

class T(unittest.TestCase):
    def setUp(self):
        self.m = Memory(tempfile.mkdtemp()); self.a = Agent(self.m)
    def test_learning(self):
        self.a.command("تعلم: عاصمة المغرب هي الرباط")
        self.assertTrue(self.m.search("ما عاصمة المغرب؟"))
        self.a.command("خطأ: 1")
        self.assertFalse(self.m.search("ما عاصمة المغرب؟"))
        self.assertIn("الرباط", self.a.command("أصل: 1"))
    def test_project_and_reward(self):
        self.a.command("اقترح"); self.a.command("اصنع: 1")
        self.assertTrue((self.m.folder / "games/game_1.html").exists())
        before = dict(self.m.interests())["الألعاب"]
        self.a.command("أحسنت")
        self.assertEqual(dict(self.m.interests())["الألعاب"], before + 1)
    def test_question(self):
        self.a.command("اسألني"); self.a.command("سامي")
        self.assertIn("سامي", self.m.rows("user")[0][2])
        self.assertNotIn("ما اسمك", self.a.command("اسألني"))
    def test_stop(self):
        self.a.command("توقف")
        self.assertIsNone(self.a.idle())

class Extra(unittest.TestCase):
    def setUp(self): self.m = Memory(tempfile.mkdtemp())
    def test_mood(self):
        mood = Mood(self.m)
        mood.react("أنت غبي"); self.assertNotIn("غاضب", mood.name())
        mood.react("غبي"); mood.react("غبي"); self.assertIn("غاضب", mood.name())
        for _ in range(8): mood.react("آسف")
        self.assertEqual((mood.score(), mood.name()), (2, "😐 عادي"))
    def test_backup(self):
        self.m.add("lesson", "قديم"); path = backup(self.m); self.m.add("lesson", "جديد")
        restore(self.m, path)
        self.assertEqual([r[2] for r in self.m.rows("lesson")], ["قديم"])

unittest.main()
