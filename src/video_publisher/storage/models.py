from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class VideoStatus(str, Enum):
    PENDING = "pending"
    SCRIPTING = "scripting"
    VOICING = "voicing"
    TRANSCRIBING = "transcribing"
    FETCHING_FOOTAGE = "fetching_footage"
    ASSEMBLING = "assembling"
    AWAITING_APPROVAL = "awaiting_approval"
    PUBLISHING = "publishing"
    PUBLISHED = "published"
    FAILED = "failed"
    REWORK = "rework"


@dataclass
class VideoJob:
    topic: str
    id: int = 0
    status: VideoStatus = VideoStatus.PENDING
    script_text: str = ""
    audio_path: str = ""
    transcript_json: str = ""
    footage_paths: str = ""       # JSON-список путей к клипам
    video_path: str = ""
    youtube_url: str = ""
    telegram_message_id: int = 0
    error_message: str = ""
    created_at: datetime = field(default_factory=datetime.utcnow)
    published_at: datetime | None = None
