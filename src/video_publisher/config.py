from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    telegram_bot_token: str
    telegram_owner_id: int

    openrouter_api_key: str
    openrouter_model: str = "anthropic/claude-3-haiku"

    elevenlabs_api_key: str
    elevenlabs_voice_id: str

    openai_api_key: str

    pexels_api_key: str

    creatomate_api_key: str
    creatomate_template_id: str

    youtube_client_id: str
    youtube_client_secret: str
    youtube_token_file: str = "data/youtube_token.json"

    google_sheets_id: str
    google_credentials_json: str = "data/google_credentials.json"

    db_path: str = "data/video_publisher.db"
    videos_dir: str = "data/videos"
    timezone: str = "Europe/Moscow"
    log_level: str = "INFO"

    class Config:
        env_file = ".env"


settings = Settings()
