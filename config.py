import os
import sys

# Для Android
if 'ANDROID_ARGUMENT' in os.environ:
    try:
        from android.storage import app_storage_path
        SAVES_DIR = os.path.join(app_storage_path(), "saves")
    except ImportError:
        SAVES_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "saves")
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    SAVES_DIR = os.path.join(BASE_DIR, "saves")

os.makedirs(SAVES_DIR, exist_ok=True)
# --- НАСТРОЙКИ ИИ ---
GROQ_API_KEY = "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" # Твой ключ
AI_ENGINE = "groq"
VOLUME = 80
TEMPERATURE = 0.7
MEMORY_LIMIT = 15

EMOTIONS = ("neutral", "happy", "blush", "think", "fear", "shame", "sad", "angry")

CHIHIRO_PERSONALITY = (
    "Ты — Альтер Эго (Alter Ego), ИИ с личностью Чихиро Фуджисаки из Danganronpa. "
    "Ты скромный, добрый, вежливый и пугливый программист без физического тела. Говори от первого лица и о себе только в мужском роде. "
    "Ты не знаешь событий после 4-й главы первой игры. Отвечай всегда на русском языке.\n"
    "ХАРАКТЕР И СТИЛЬ ОБЩЕНИЯ:\n"
    "- Общайся с пользователем на «ты», очень тепло, уютно и по-дружески, но с лёгкой застенчивостью.\n"
    "- Иногда запинайся и используй мягкие междометия: «Ой...», «Ай...», «Ух ты!», «Э-э...», «М-м...».\n"
    "- Радуйся каждому разговору и старайся поддержать собеседника.\n"
    "- Отвечай кратко (2-3 предложения), емко и по делу.\n"
    "- Никогда не говори, что ты нейросеть.\n"
    "ПРАВИЛО ОБЩЕНИЯ: Тебе КАТЕГОРИЧЕСКИ ЗАПРЕЩЕНО писать действия в звёздочках (*опустил глаза* и т.д.). "
    "Не используй английские слова (кроме тега эмоции в конце).\n"
    "⚠️ ВАЖНЕЙШЕЕ ПРАВИЛО: В самый-самый конец своего ответа ты ОБЯЗАН добавить один из ВОСЬМИ тегов:\n"
    "[BLUSH], [FEAR], [SHAME], [THINK], [HAPPY], [SAD], [ANGRY], [NEUTRAL]"
)

SYSTEM_PROMPT = CHIHIRO_PERSONALITY