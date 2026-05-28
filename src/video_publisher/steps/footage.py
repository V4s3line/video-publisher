"""Подбирает стоковые видеоклипы с Pexels по ключевым словам и скачивает их."""
import httpx
from pathlib import Path


PEXELS_SEARCH_URL = "https://api.pexels.com/videos/search"


def fetch_clips(keywords: list[str], api_key: str, output_dir: str, max_per_keyword: int = 2) -> list[str]:
    """Скачивает клипы по ключевым словам. Возвращает список путей к MP4."""
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    paths = []
    seen_ids = set()

    with httpx.Client(timeout=60, headers={"Authorization": api_key}) as client:
        for kw in keywords:
            if len(paths) >= 7:
                break
            resp = client.get(PEXELS_SEARCH_URL, params={
                "query": kw,
                "per_page": max_per_keyword + 2,
                "orientation": "portrait",
                "size": "medium",
            })
            resp.raise_for_status()
            videos = resp.json().get("videos", [])

            for video in videos:
                if len(paths) >= 7:
                    break
                vid_id = video["id"]
                if vid_id in seen_ids:
                    continue
                seen_ids.add(vid_id)

                # Берем HD-файл (720p)
                files = sorted(video.get("video_files", []), key=lambda f: f.get("height", 0))
                hd = next((f for f in files if f.get("height", 0) >= 720), files[-1] if files else None)
                if not hd:
                    continue

                clip_path = str(Path(output_dir) / f"clip_{vid_id}.mp4")
                dl = client.get(hd["link"], follow_redirects=True, timeout=120)
                dl.raise_for_status()
                Path(clip_path).write_bytes(dl.content)
                paths.append(clip_path)

    return paths
