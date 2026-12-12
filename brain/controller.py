import datetime
import logging
from brain.intent_parser import IntentParser
from services import memory_service, task_service, automation, weather_service

log = logging.getLogger(__name__)

class AssistantController:
    def __init__(self):
        self.parser = None
        self.stopped = False

    def emergency_stop(self):
        self.stopped = True

    def resume(self):
        self.stopped = False

    def handle(self, text):
        if self.stopped:
            return "ARIS is stopped. Press Resume before using me."
        text = text.strip()
        if not text:
            return "Please say or type something."
        memory_service.save_chat("user", text)
        low = text.lower()
        if "time" in low or "date" in low or "samay" in low or "tarikh" in low:
            answer = datetime.datetime.now().strftime("It is %I:%M %p on %A, %d %B %Y.")
            memory_service.save_chat("assistant", answer)
            return answer
        if self.parser is None:
            self.parser = IntentParser()
        try:
            result = self.parser.parse(text)
            action, params = result["action"], result["params"]
            action_result = ""
            if action == "open_app":
                ok, action_result = automation.run_action(action, params)
                if not ok: action_result = "I could not do that: " + action_result
            elif action == "web_search":
                ok, action_result = automation.run_action(action, params)
            elif action == "remember":
                action_result = memory_service.remember(str(params.get("text", "")))
            elif action == "add_task":
                action_result = task_service.add_task(str(params.get("text", "")))
            elif action == "list_tasks":
                tasks = task_service.get_tasks()
                action_result = "No pending tasks." if not tasks else "Pending tasks: " + "; ".join(f'{t["id"]}: {t["title"]}' for t in tasks)
            elif action == "weather":
                action_result = weather_service.current_weather(str(params.get("city", "Anand")))
            answer = result["reply"]
            if action_result:
                answer = (answer + "\n" + action_result).strip()
            if not answer:
                answer = action_result or "I am ready."
        except Exception as exc:
            log.exception("Assistant request failed")
            answer = f"AI service error: {exc}"
        memory_service.save_chat("assistant", answer)
        return answer
