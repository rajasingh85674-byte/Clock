from gemini_brain import ask_gemini

def run_ai(prompt: str, model: str = "gemini-flash-latest") -> str:
    return ask_gemini(prompt, model=model)
