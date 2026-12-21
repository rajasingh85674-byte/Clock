import json, os, urllib.request, urllib.error

ENV_PATH = os.path.expanduser("~/.omniroute/.env")

def _load_key() -> str:
    key = os.environ.get("PROVIDER_API_KEY", "").strip()
    if key:
        return key
    if os.path.exists(ENV_PATH):
        with open(ENV_PATH, "r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                line = line.strip()
                if line.startswith("export "):
                    line = line[7:].strip()
                if line.startswith("PROVIDER_API_KEY="):
                    val = line.split("=", 1)[1].strip().strip('"').strip("'")
                    if val:
                        os.environ["PROVIDER_API_KEY"] = val
                        return val
    return ""

def ask_gemini(prompt: str, model: str = "gemini-flash-latest") -> str:
    key = _load_key()
    if not key:
        return "ERR: PROVIDER_API_KEY nahi mili"
    models = [model, "gemini-flash-lite-latest", "gemini-3.1-flash-lite-preview", "gemini-3-flash-preview"]
    seen, last_err = set(), ""
    for m in models:
        if m in seen:
            continue
        seen.add(m)
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent?key={key}"
        payload = {"contents": [{"parts": [{"text": prompt}]}]}
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=35) as r:
                data = json.loads(r.read().decode("utf-8", "ignore"))
            return data["candidates"][0]["content"]["parts"][0]["text"]
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", "ignore")[:250]
            last_err = f"HTTP {e.code} ({m}): {body}"
            if e.code not in (404, 429, 500, 502, 503):
                return last_err
        except Exception as e:
            last_err = f"ERR ({m}): {e}"
    return last_err

if __name__ == "__main__":
    print(ask_gemini("Sirf OK likho aur batao kaunsa model active hai."))
