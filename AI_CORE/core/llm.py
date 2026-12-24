import json, urllib.request

SERVER = "http://127.0.0.1:8080/v1/chat/completions"

def ask(system, user):
    """يرجع رد النموذج المحلي، أو None إذا لم يكن متاحاً."""
    body = json.dumps({"messages": [{"role": "system", "content": system},
        {"role": "user", "content": user[:3000]}], "max_tokens": 100}).encode()
    try:
        req = urllib.request.Request(SERVER, body, {"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=1800) as r:
            answer = json.load(r)["choices"][0]["message"]["content"]
            return answer.split("</think>")[-1].replace("**", "").strip() or None
    except Exception:
        return None
