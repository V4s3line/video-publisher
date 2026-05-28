"""CLI: py -m video_publisher [serve|run-once|status]"""
import asyncio
import logging
import sys

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
import pytz

from .config import settings
from .storage.repository import VideoRepository
from .pipeline import Pipeline
from .bot.approval import ApprovalBot

logging.basicConfig(
    level=settings.log_level,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
log = logging.getLogger(__name__)


async def main_serve():
    repo = VideoRepository(settings.db_path)
    await repo.init()

    bot = ApprovalBot(settings.telegram_bot_token, settings.telegram_owner_id)
    pipeline = Pipeline(repo, bot)

    bot.set_callbacks(
        publish_cb=pipeline.publish,
        reject_cb=pipeline.reject,
        rework_cb=pipeline.rework,
    )

    tz = pytz.timezone(settings.timezone)
    scheduler = AsyncIOScheduler(timezone=tz)
    scheduler.add_job(pipeline.run_once, CronTrigger(hour=12, minute=0, timezone=tz))
    scheduler.start()

    log.info("Планировщик запущен. Публикация в 12:00 МСК.")
    await bot.start_polling()


async def main_run_once():
    repo = VideoRepository(settings.db_path)
    await repo.init()
    pipeline = Pipeline(repo, approval_bot=None)
    job_id = await pipeline.run_once()
    if job_id:
        print(f"Задача #{job_id} выполнена. Проверь data/videos/{job_id}/final.mp4")
    else:
        print("Нет тем в очереди или ошибка. Проверь Google Sheets.")


async def main_status():
    repo = VideoRepository(settings.db_path)
    await repo.init()
    jobs = await repo.get_all()
    if not jobs:
        print("Задач нет.")
        return
    print(f"{'ID':>4}  {'Статус':<20}  {'Тема'}")
    print("-" * 60)
    for j in jobs:
        print(f"{j.id:>4}  {j.status.value:<20}  {j.topic[:40]}")


COMMANDS = {
    "serve": main_serve,
    "run-once": main_run_once,
    "status": main_status,
}

cmd = sys.argv[1] if len(sys.argv) > 1 else "serve"
if cmd not in COMMANDS:
    print(f"Команды: {', '.join(COMMANDS)}")
    sys.exit(1)

asyncio.run(COMMANDS[cmd]())
