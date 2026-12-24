import re, urllib.request
from html.parser import HTMLParser

class _Text(HTMLParser):
    def __init__(self):
        super().__init__(); self.parts, self.skip = [], 0
    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "nav", "header", "footer"): self.skip += 1
    def handle_endtag(self, tag):
        if tag in ("script", "style", "nav", "header", "footer") and self.skip: self.skip -= 1
    def handle_data(self, data):
        if not self.skip and data.strip(): self.parts.append(data.strip())

def chunks(html, size=280, most=10):
    """نص الصفحة مقسم إلى دروس قصيرة يستطيع العقل قراءتها."""
    p = _Text(); p.feed(html)
    out, current = [], ""
    for word in " ".join(p.parts).split():
        if len(current) + len(word) >= size: out.append(current); current = ""
        current = (current + " " + word).strip()
    if current: out.append(current)
    return out[:most]

def read_page(url):
    if not re.match(r"https?://", url): return []
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 AI-CORE"})
        with urllib.request.urlopen(req, timeout=30) as r:
            raw = r.read(1_000_000)
            return chunks(raw.decode(r.headers.get_content_charset() or "utf-8", "replace"))
    except Exception:
        return []
