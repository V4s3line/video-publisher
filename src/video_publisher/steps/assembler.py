"""Сборка финального MP4 через Creatomate API."""
import httpx
import time
from pathlib import Path

CREATOMATE_URL = "https://api.creatomate.com/v1/renders"
POLL_INTERVAL = 5   # секунд


def assemble(
    template_id: str,
    audio_path: str,
    footage_paths: list[str],
    subtitles: list[dict],
    title: str,
    api_key: str,
    output_path: str,
) -> str:
    """
    Отправляет задание в Creatomate, ждет завершения, скачивает MP4.
    subtitles: [{text, start, end}] — из transcriber.words_to_subtitle_chunks
    Возвращает output_path.
    """
    modifications = {
        "audio": _upload_or_url(audio_path),
        "title_text": title,
        "subtitles": subtitles,
    }

    for i, path in enumerate(footage_paths[:6]):
        modifications[f"clip_{i + 1}"] = _upload_or_url(path)

    payload = {
        "template_id": template_id,
        "modifications": modifications,
    }

    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}

    with httpx.Client(timeout=30) as client:
        resp = client.post(CREATOMATE_URL, headers=headers, json=payload)
        resp.raise_for_status()
        renders = resp.json()
        render_id = renders[0]["id"]

    final_url = _poll_until_done(render_id, api_key)

    with httpx.Client(timeout=120) as client:
        dl = client.get(final_url, follow_redirects=True)
        dl.raise_for_status()

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    Path(output_path).write_bytes(dl.content)
    return output_path


def _poll_until_done(render_id: str, api_key: str, max_wait: int = 300) -> str:
    headers = {"Authorization": f"Bearer {api_key}"}
    url = f"{CREATOMATE_URL}/{render_id}"
    waited = 0

    with httpx.Client(timeout=15) as client:
        while waited < max_wait:
            resp = client.get(url, headers=headers)
            resp.raise_for_status()
            data = resp.json()
            status = data.get("status")

            if status == "succeeded":
                return data["url"]
            if status == "failed":
                raise RuntimeError(f"Creatomate render failed: {data.get('error_message')}")

            time.sleep(POLL_INTERVAL)
            waited += POLL_INTERVAL

    raise TimeoutError(f"Creatomate render timed out after {max_wait}s")


def _upload_or_url(path: str) -> str:
    # Creatomate принимает публичные URL или base64. Пока возвращаем путь —
    # в реальной интеграции нужно загрузить файл в облако и вернуть URL.
    # TODO: заменить на загрузку в Yandex Object Storage / S3.
    return path
