import json
from brain.gemini_client import GeminiClient

SYSTEM_PROMPT = '''
You are ARIS, a safe desktop assistant. Reply in the user's language (English/Hindi/Hinglish).
Return ONLY JSON with keys: reply, action, params.
Allowed actions: none, open_app, web_search, remember, add_task, list_tasks, weather.
Never invent that an action succeeded. Never request shell commands or code execution.
For open_app, params.name must be one of: notepad, calculator, paint, explorer.
For web_search, params.query is the search phrase.
For remember/add_task, params.text is the text to save.
For weather, params.city is a city name.
If the user asks to send an email/message, do not send it; explain that recipient and content must be confirmed through dedicated controls.
'''

class IntentParser:
    def __init__(self):
        self.ai = GeminiClient()

    def parse(self, user_text):
        raw = self.ai.ask(SYSTEM_PROMPT + "\nUser: " + user_text)
        try:
            start, end = raw.find("{"), raw.rfind("}")
            data = json.loads(raw[start:end+1])
            if not isinstance(data, dict):
                raise ValueError("JSON must be an object")
            action = data.get("action", "none")
            if action not in {"none","open_app","web_search","remember","add_task","list_tasks","weather"}:
                action = "none"
            return {"reply": str(data.get("reply", "")), "action": action, "params": data.get("params") or {}}
        except Exception:
            return {"reply": raw, "action": "none", "params": {}}
