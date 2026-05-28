"""Транскрипция MP3 через OpenAI Whisper — возвращает тайминги слов."""
import json
from openai import OpenAI
from pathlib import Path


def transcribe(audio_path: str, api_key: str) -> list[dict]:
    """Возвращает список: [{"word": "...", "start": 0.0, "end": 0.5}, ...]"""
    client = OpenAI(api_key=api_key)

    with open(audio_path, "rb") as f:
        response = client.audio.transcriptions.create(
            model="whisper-1",
            file=f,
            response_format="verbose_json",
            timestamp_granularities=["word"],
        )

    words = []
    for w in (response.words or []):
        words.append({"word": w.word, "start": w.start, "end": w.end})

    return words


def words_to_subtitle_chunks(words: list[dict], chunk_size: int = 4) -> list[dict]:
    """Группирует слова в субтитры по chunk_size слов. Возвращает [{text, start, end}]."""
    chunks = []
    for i in range(0, len(words), chunk_size):
        group = words[i:i + chunk_size]
        chunks.append({
            "text": " ".join(w["word"] for w in group),
            "start": group[0]["start"],
            "end": group[-1]["end"],
        })
    return chunks
