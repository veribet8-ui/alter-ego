import json
import re
import urllib.request
from config import EMOTIONS, MODEL_NAME, OLLAMA_URL, SYSTEM_PROMPT

class AlterEgoBrain:
    def __init__(self, url: str = OLLAMA_URL, model: str = MODEL_NAME):
        self.url = url.rstrip("/")
        self.model = model
        self.messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    def update_settings(self, temperature: float, memory_limit: int):
        pass # Заглушка, чтобы интерфейс не ругался

    def reset(self) -> None:
        self.messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    @staticmethod
    def extract_emotion_and_clean(raw_text: str) -> tuple[str, str]:
        emotion = "neutral"
        cleaned = raw_text
        for emo in EMOTIONS:
            tag = f"[{emo.upper()}]"
            if tag in cleaned:
                emotion = emo
                cleaned = cleaned.replace(tag, "")
                break
        cleaned = re.sub(r"\[[A-Z_]+\]", "", cleaned)
        cleaned = re.sub(r"\*.*?\*", "", cleaned)
        cleaned = re.sub(r"\s+", " ", cleaned).strip()
        if not cleaned:
            cleaned = "Ой... я немного растерялся."
        return cleaned, emotion

    def ask(self, user_text: str) -> tuple[str, str]:
        text = user_text.strip()
        if not text: return "", "neutral"
        self.messages.append({"role": "user", "content": text})
        payload = json.dumps({
            "model": self.model,
            "messages": self.messages,
            "stream": False,
            "options": {"temperature": 0.6, "num_predict": 180},
        }).encode("utf-8")
        req = urllib.request.Request(f"{self.url}/api/chat", data=payload, headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                raw_reply = data["message"]["content"].strip()
                clean_reply, emotion = self.extract_emotion_and_clean(raw_reply)
                self.messages.append({"role": "assistant", "content": clean_reply})
                return clean_reply, emotion
        except Exception as exc:
            self.messages.pop()
            raise RuntimeError(f"Ошибка связи с Ollama: {exc}") from exc

    def save_to_file(self, file_path: str) -> None:
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(self.messages, f, ensure_ascii=False, indent=4)

    def load_from_file(self, file_path: str) -> None:
        with open(file_path, "r", encoding="utf-8") as f:
            self.messages = json.load(f)