# CLAUDE.md — video-publisher

## Проект

AI-пайплайн генерации юридических видео на YouTube. Владелец: Илья.
Репозиторий: https://github.com/Kaka-ai/video-publisher (создать)

## Запуск

```powershell
cd "C:\Users\Иван Людоебов 14\video-publisher"
py -m video_publisher run-once   # тест: одно видео
py -m video_publisher serve      # планировщик
py -m video_publisher status     # статус задач
```

## Тесты

```powershell
pytest tests/ -v
```

## Стек

- Python 3.14 (py, не python)
- aiogram 3.x (Telegram)
- aiosqlite (SQLite)
- APScheduler AsyncIOScheduler + CronTrigger
- httpx (async HTTP клиент для API-вызовов)

## Архитектурные принципы

- Каждый step — чистая функция (вход: данные/путь, выход: данные/путь)
- pipeline.py только оркестрирует — никакой бизнес-логики
- Все внешние API-вызовы только в steps/
- Telegram-бот — только в bot/
- SQLite — только через storage/repository.py

## Связанные проекты

- quiz-publisher: `C:\Users\Иван Людоебов 14\quiz-publisher\` — паттерны Telegram-бота и APScheduler
- Бот для одобрения: копировать структуру из quiz-publisher/src/quiz_publisher/

## Ключевые API

- OpenRouter: https://openrouter.ai/api/v1 (совместим с OpenAI SDK)
- ElevenLabs: https://api.elevenlabs.io/v1
- Creatomate: https://api.creatomate.com/v1
- YouTube Data API v3: через google-api-python-client
- Pexels: https://api.pexels.com/videos

## .env переменные

```
TELEGRAM_BOT_TOKEN=
TELEGRAM_OWNER_ID=424729852
OPENROUTER_API_KEY=
ELEVENLABS_API_KEY=
ELEVENLABS_VOICE_ID=
OPENAI_API_KEY=
PEXELS_API_KEY=
CREATOMATE_API_KEY=
CREATOMATE_TEMPLATE_ID=
YOUTUBE_CLIENT_ID=
YOUTUBE_CLIENT_SECRET=
GOOGLE_SHEETS_ID=
GOOGLE_CREDENTIALS_JSON=path/to/credentials.json
DB_PATH=data/video_publisher.db
VIDEOS_DIR=data/videos
TIMEZONE=Europe/Moscow
LOG_LEVEL=INFO
```
