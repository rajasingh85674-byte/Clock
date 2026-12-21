import json
import os
import urllib.error
import urllib.request

STATE_FILE = "router_state.json"


def build_providers():
    providers = [
        {
            "name": "primary_free",
            "url": os.getenv("AI1_URL", "https://openrouter.ai/api/v1/chat/completions"),
            "key": os.getenv("AI1_KEY", ""),
            "model": os.getenv("AI1_MODEL", "openrouter/free"),
        },
        {
            "name": "backup_secondary",
            "url": os.getenv("AI2_URL", "https://api.openai.com/v1/chat/completions"),
            "key": os.getenv("AI2_KEY", ""),
            "model": os.getenv("AI2_MODEL", "gpt-4o-mini"),
        },
    ]
    if os.getenv("USE_CLAUDE") == "1" and os.getenv("CLAUDE_KEY"):
        providers.append(
            {
                "name": "claude_on_demand",
                "url": os.getenv("CLAUDE_URL", "https://openrouter.ai/api/v1/chat/completions"),
                "key": os.getenv("CLAUDE_KEY", ""),
                "model": os.getenv("CLAUDE_MODEL", "anthropic/claude-sonnet-4"),
            }
        )
    return providers


def load_state():
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"last_provider": None, "files": {}, "last_note": ""}


def save_state(state):
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)


def run_task(target_file: str, instruction: str, current_code: str = "") -> str:
    state = load_state()
    system_prompt = (
        "You are a coding assistant inside a mobile app. "
        "Return ONLY complete, valid code for the requested file."
    )
    user_prompt = (
        f"Target file: {target_file}\n"
        f"Previous note: {state.get('last_note', '')}\n"
        f"Instruction: {instruction}\n"
        f"Current code:\n{current_code[:4000]}"
    )

    last_err = None
    for p in build_providers():
        if not p["key"]:
            continue
        payload = json.dumps(
            {
                "model": p["model"],
                "temperature": 0.2,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
            }
        ).encode("utf-8")
        req = urllib.request.Request(
            p["url"],
            data=payload,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {p['key']}",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                code = data["choices"][0]["message"]["content"].strip()
                if code.startswith("```"):
                    lines = code.splitlines()[1:]
                    if lines and lines[-1].startswith("```"):
                        lines = lines[:-1]
                    code = "\n".join(lines).strip()

                os.makedirs(os.path.dirname(target_file) or ".", exist_ok=True)
                with open(target_file, "w", encoding="utf-8") as f:
                    f.write(code + "\n")

                state["last_provider"] = p["name"]
                state["files"][target_file] = len(code)
                state["last_note"] = f"Updated {target_file} via {p['name']}"
                save_state(state)
                return code
        except urllib.error.HTTPError as e:
            last_err = f"{p['name']} HTTP {e.code}"
            if e.code in (401, 402, 403, 408, 409, 429, 500, 502, 503, 504):
                continue
            raise
        except Exception as e:
            last_err = f"{p['name']} ERR {e}"
            continue

    raise RuntimeError(f"All providers failed: {last_err}")
