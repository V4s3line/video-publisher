"""Генерирует сценарий видео через OpenRouter (OpenAI-совместимый API)."""
import json
from openai import OpenAI

SYSTEM_PROMPT = """Ты опытный сценарист юридического YouTube-канала.
Пишешь короткие вирусные видео (60 секунд) для предпринимателей и физлиц.
Тон: уверенный, простой, без юридического жаргона. Говоришь как умный друг-юрист.
Никаких конкретных гарантий результата. В конце — призыв подписаться или написать в комментарии."""

SCRIPT_SCHEMA = {
    "type": "object",
    "properties": {
        "hook": {"type": "string", "description": "Первые 3 секунды. Цепляющий вопрос или факт."},
        "body": {"type": "string", "description": "45 секунд. Суть: проблема → решение → объяснение."},
        "cta": {"type": "string", "description": "12 секунд. Призыв к действию."},
        "keywords": {"type": "array", "items": {"type": "string"}, "description": "5-7 ключевых слов для подбора стокового видео."},
        "title": {"type": "string", "description": "Заголовок для YouTube (до 70 символов)."},
        "description": {"type": "string", "description": "Описание для YouTube (150-200 символов) + хештеги."},
    },
    "required": ["hook", "body", "cta", "keywords", "title", "description"],
}


def generate_script(topic: str, notes: str, api_key: str, model: str) -> dict:
    """Возвращает dict с ключами: hook, body, cta, keywords, title, description."""
    client = OpenAI(
        api_key=api_key,
        base_url="https://openrouter.ai/api/v1",
    )

    user_prompt = f"Тема: {topic}"
    if notes:
        user_prompt += f"\nДополнительные тезисы: {notes}"

    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        response_format={
            "type": "json_schema",
            "json_schema": {"name": "script", "schema": SCRIPT_SCHEMA, "strict": True},
        },
    )

    return json.loads(response.choices[0].message.content)


def script_to_text(script: dict) -> str:
    """Полный текст для TTS: hook + body + cta."""
    return f"{script['hook']} {script['body']} {script['cta']}"
