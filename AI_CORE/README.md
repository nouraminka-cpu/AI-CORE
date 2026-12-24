# AI CORE (ألفا 0.9.2)
رفيق محلي لويندوز. العقل: Qwen3.5 0.8B عبر llama.cpp (ينزله brain.bat).

## التشغيل من المصدر
ثبت Python 3.8 أو أحدث، ثم: `python main.py` وشغل `brain.bat` (يحتاج مجلد python الخاص بالمثبت لنسخ ملفات vcruntime، أو Visual C++ Redistributable).

## الاختبارات
`python tests.py` و `python test_v02.py` و `python test_sandbox.py`

## الملفات
- main.py: الواجهة وربط الأجزاء
- core/: الذاكرة، المزاج، وقت الفراغ، الحماية، الشريط العائم وغيرها
- installer.nsi و build_python.py: لبناء المثبت (على Linux مع NSIS، والمسارات داخلهما تخص جهاز البناء)

## حدود
لم تختبر كل الميزات على Windows. الحماية داخل Python وليست عزلا من نظام التشغيل.
