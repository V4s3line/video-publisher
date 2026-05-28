"""Главный оркестратор пайплайна. Запускает шаги последовательно, обновляет статус."""
import json
import logging
import os
from pathlib import Path
from datetime import datetime

from .config import settings
from .storage.models import VideoStatus
from .storage.repository import VideoRepository
from .steps import content_plan, scriptwriter, voice, transcriber, footage, assembler, publisher

log = logging.getLogger(__name__)


class Pipeline:
    def __init__(self, repo: VideoRepository, approval_bot=None):
        self.repo = repo
        self.bot = approval_bot

    async def run_once(self) -> int | None:
        """Берет одну тему из Sheets и гонит через весь пайплайн до Telegram-approval.
        Возвращает job_id или None если тем нет."""

        log.info("Ищем тему в Google Sheets...")
        topic_data = content_plan.get_pending_topic(
            settings.google_sheets_id,
            settings.google_credentials_json,
        )
        if not topic_data:
            log.info("Нет тем со статусом pending.")
            return None

        topic = topic_data["topic"]
        notes = topic_data.get("notes", "")
        sheets_row = topic_data["row"]

        job = await self.repo.create(topic)
        job_id = job.id
        video_dir = Path(settings.videos_dir) / str(job_id)
        video_dir.mkdir(parents=True, exist_ok=True)

        try:
            # Шаг 1: Сценарий
            log.info(f"[{job_id}] Генерируем сценарий...")
            await self.repo.update_status(job_id, VideoStatus.SCRIPTING)
            script = scriptwriter.generate_script(
                topic, notes,
                api_key=settings.openrouter_api_key,
                model=settings.openrouter_model,
            )
            script_text = scriptwriter.script_to_text(script)
            await self.repo.update_status(job_id, VideoStatus.VOICING, script_text=json.dumps(script, ensure_ascii=False))

            # Шаг 2: Озвучка
            log.info(f"[{job_id}] Синтезируем голос...")
            audio_path = str(video_dir / "audio.mp3")
            voice.synthesize(
                script_text,
                voice_id=settings.elevenlabs_voice_id,
                api_key=settings.elevenlabs_api_key,
                output_path=audio_path,
            )
            await self.repo.update_status(job_id, VideoStatus.TRANSCRIBING, audio_path=audio_path)

            # Шаг 3: Транскрипция
            log.info(f"[{job_id}] Транскрибируем...")
            words = transcriber.transcribe(audio_path, api_key=settings.openai_api_key)
            subtitles = transcriber.words_to_subtitle_chunks(words)
            transcript_json = json.dumps(subtitles, ensure_ascii=False)
            await self.repo.update_status(job_id, VideoStatus.FETCHING_FOOTAGE, transcript_json=transcript_json)

            # Шаг 4: Стоковое видео
            log.info(f"[{job_id}] Скачиваем клипы с Pexels...")
            clips = footage.fetch_clips(
                script["keywords"],
                api_key=settings.pexels_api_key,
                output_dir=str(video_dir / "clips"),
            )
            footage_paths_json = json.dumps(clips)
            await self.repo.update_status(job_id, VideoStatus.ASSEMBLING, footage_paths=footage_paths_json)

            # Шаг 5: Монтаж
            log.info(f"[{job_id}] Монтируем видео в Creatomate...")
            final_video_path = str(video_dir / "final.mp4")
            assembler.assemble(
                template_id=settings.creatomate_template_id,
                audio_path=audio_path,
                footage_paths=clips,
                subtitles=subtitles,
                title=script["title"],
                api_key=settings.creatomate_api_key,
                output_path=final_video_path,
            )
            await self.repo.update_status(job_id, VideoStatus.AWAITING_APPROVAL, video_path=final_video_path)

            # Шаг 6: Отправляем в Telegram
            if self.bot:
                log.info(f"[{job_id}] Отправляем на одобрение в Telegram...")
                msg_id = await self.bot.send_for_approval(
                    job_id=job_id,
                    video_path=final_video_path,
                    script_text=script_text,
                    topic=topic,
                )
                await self.repo.update_status(job_id, VideoStatus.AWAITING_APPROVAL, telegram_message_id=msg_id)
            else:
                log.info(f"[{job_id}] Бот не задан — публикуем напрямую.")
                await self.publish(job_id)

            return job_id

        except Exception as e:
            log.exception(f"[{job_id}] Ошибка пайплайна: {e}")
            await self.repo.update_status(job_id, VideoStatus.FAILED, error_message=str(e))
            content_plan.mark_failed(
                settings.google_sheets_id,
                settings.google_credentials_json,
                sheets_row,
                str(e),
            )
            if self.bot:
                await self.bot.notify(f"❌ Ошибка в задаче #{job_id} ({topic[:50]}):\n{e}")
            return None

    async def publish(self, job_id: int):
        """Публикует одобренное видео на YouTube."""
        job = await self.repo.get_by_id(job_id)
        if not job or not job.video_path:
            log.error(f"[{job_id}] Не найдено видео для публикации.")
            return

        script_data = json.loads(job.script_text) if job.script_text else {}
        await self.repo.update_status(job_id, VideoStatus.PUBLISHING)

        try:
            url = publisher.upload_to_youtube(
                video_path=job.video_path,
                title=script_data.get("title", job.topic),
                description=script_data.get("description", ""),
                client_id=settings.youtube_client_id,
                client_secret=settings.youtube_client_secret,
                token_file=settings.youtube_token_file,
            )
            await self.repo.update_status(
                job_id, VideoStatus.PUBLISHED,
                youtube_url=url,
                published_at=datetime.utcnow().isoformat(),
            )
            log.info(f"[{job_id}] Опубликовано: {url}")
            if self.bot:
                await self.bot.notify(f"✅ Опубликовано: {url}")
        except Exception as e:
            log.exception(f"[{job_id}] Ошибка публикации: {e}")
            await self.repo.update_status(job_id, VideoStatus.FAILED, error_message=str(e))

    async def reject(self, job_id: int):
        await self.repo.update_status(job_id, VideoStatus.FAILED, error_message="Отклонено пользователем")

    async def rework(self, job_id: int):
        await self.repo.update_status(job_id, VideoStatus.REWORK)
