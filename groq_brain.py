import json
import re
import urllib.request
import urllib.error
from config import EMOTIONS, SYSTEM_PROMPT

class GroqBrain:
    def __init__(self, api_key: str, model: str = "openai/gpt-oss-120b"):
        self.api_key = api_key
        self.model = model
        self.url = "https://api.groq.com/openai/v1/chat/completions"
        self.messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        self.temperature = 0.7
        self.memory_limit = 15

    def update_settings(self, temperature: float, memory_limit: int):
        self.temperature = temperature
        self.memory_limit = memory_limit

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
        if not text:
            return "", "neutral"

        self.messages.append({"role": "user", "content": text})
        
        if len(self.messages) > self.memory_limit * 2:
            self.messages = [self.messages[0]] + self.messages[-self.memory_limit*2:]

        payload = json.dumps({
            "model": self.model,
            "messages": self.messages,
            "temperature": self.temperature,
            "max_tokens": 250
        }).encode("utf-8")

        req = urllib.request.Request(
            self.url,
            data=payload,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}",
                "Accept": "application/json",
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            },
        )
        
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                raw_reply = data["choices"][0]["message"]["content"].strip()
                clean_reply, emotion = self.extract_emotion_and_clean(raw_reply)
                self.messages.append({"role": "assistant", "content": clean_reply})
                return clean_reply, emotion
        except urllib.error.HTTPError as exc:
            error_body = exc.read().decode("utf-8")
            self.messages.pop()
            raise RuntimeError(f"HTTP {exc.code}: {error_body}")
        except Exception as exc:
            self.messages.pop()
            raise RuntimeError(f"Ошибка: {repr(exc)}") from exc

    def save_to_file(self, file_path: str) -> None:
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(self.messages, f, ensure_ascii=False, indent=4)

    def load_from_file(self, file_path: str) -> None:
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        self.messages = data