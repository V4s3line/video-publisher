import aiosqlite
import json
from datetime import datetime
from .models import VideoJob, VideoStatus


CREATE_TABLE = """
CREATE TABLE IF NOT EXISTS video_jobs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    topic TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending',
    script_text TEXT DEFAULT '',
    audio_path TEXT DEFAULT '',
    transcript_json TEXT DEFAULT '',
    footage_paths TEXT DEFAULT '',
    video_path TEXT DEFAULT '',
    youtube_url TEXT DEFAULT '',
    telegram_message_id INTEGER DEFAULT 0,
    error_message TEXT DEFAULT '',
    created_at TEXT NOT NULL,
    published_at TEXT
)
"""


def _row_to_job(row) -> VideoJob:
    return VideoJob(
        id=row["id"],
        topic=row["topic"],
        status=VideoStatus(row["status"]),
        script_text=row["script_text"] or "",
        audio_path=row["audio_path"] or "",
        transcript_json=row["transcript_json"] or "",
        footage_paths=row["footage_paths"] or "",
        video_path=row["video_path"] or "",
        youtube_url=row["youtube_url"] or "",
        telegram_message_id=row["telegram_message_id"] or 0,
        error_message=row["error_message"] or "",
        created_at=datetime.fromisoformat(row["created_at"]),
        published_at=datetime.fromisoformat(row["published_at"]) if row["published_at"] else None,
    )


class VideoRepository:
    def __init__(self, db_path: str):
        self.db_path = db_path

    async def init(self):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(CREATE_TABLE)
            await db.commit()

    async def create(self, topic: str) -> VideoJob:
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute(
                "INSERT INTO video_jobs (topic, status, created_at) VALUES (?, ?, ?)",
                (topic, VideoStatus.PENDING, datetime.utcnow().isoformat()),
            )
            await db.commit()
            row = await (await db.execute("SELECT * FROM video_jobs WHERE id = ?", (cursor.lastrowid,))).fetchone()
            return _row_to_job(row)

    async def update_status(self, job_id: int, status: VideoStatus, **fields):
        updates = {"status": status.value, **{k: v for k, v in fields.items()}}
        set_clause = ", ".join(f"{k} = ?" for k in updates)
        values = list(updates.values()) + [job_id]
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(f"UPDATE video_jobs SET {set_clause} WHERE id = ?", values)
            await db.commit()

    async def get_by_id(self, job_id: int) -> VideoJob | None:
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            row = await (await db.execute("SELECT * FROM video_jobs WHERE id = ?", (job_id,))).fetchone()
            return _row_to_job(row) if row else None

    async def get_by_telegram_message_id(self, message_id: int) -> VideoJob | None:
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            row = await (await db.execute(
                "SELECT * FROM video_jobs WHERE telegram_message_id = ?", (message_id,)
            )).fetchone()
            return _row_to_job(row) if row else None

    async def get_all(self) -> list[VideoJob]:
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            rows = await (await db.execute("SELECT * FROM video_jobs ORDER BY created_at DESC")).fetchall()
            return [_row_to_job(r) for r in rows]
