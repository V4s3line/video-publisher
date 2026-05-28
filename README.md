# video-publisher

AI-пайплайн для автоматической генерации и публикации юридических видео на YouTube.

## Что это

Полностью автоматизированная система, которая:
1. Читает темы из Google Sheets
2. Генерирует сценарий через LLM (OpenRouter)
3. Озвучивает голосом Ильи (ElevenLabs)
4. Подбирает стоковое видео (Pexels)
5. Монтирует финальный MP4 (Creatomate)
6. Отправляет на одобрение в Telegram
7. Публикует на YouTube

## Стек

- Python 3.14
- aiogram 3.x — Telegram-бот для одобрения
- OpenRouter — агрегатор LLM (сценарии)
- ElevenLabs — клонирование и синтез голоса
- OpenAI Whisper — транскрипция + тайминги субтитров
- Pexels API — стоковое видео
- Creatomate — API-монтаж видео
- YouTube Data API v3 — публикация
- APScheduler — расписание (1→5 видео/день)
- aiosqlite / SQLite — состояние задач

## Архитектура

```
Google Sheets (темы)
    ↓
OpenRouter LLM (сценарий: hook + body + CTA)
    ↓
ElevenLabs (MP3 с голосом)
    ↓
Whisper (тайминги слов для субтитров)
    ↓
Pexels (стоковые клипы по ключевым словам)
    ↓
Creatomate (финальный MP4)
    ↓
Telegram-бот (одобрение: ✅ / ❌ / 🔄)
    ↓
YouTube Data API (публикация)
```

## Структура проекта

```
src/video_publisher/
├── __main__.py          # CLI: serve / run-once / status
├── pipeline.py          # главный оркестратор
├── config.py            # настройки из .env
├── steps/
│   ├── content_plan.py  # Google Sheets → темы
│   ├── scriptwriter.py  # OpenRouter → сценарий
│   ├── voice.py         # ElevenLabs → MP3
│   ├── transcriber.py   # Whisper → тайминги
│   ├── footage.py       # Pexels → видеоклипы
│   ├── assembler.py     # Creatomate → MP4
│   └── publisher.py     # YouTube → публикация
├── bot/
│   ├── approval.py      # Telegram-бот
│   └── handlers.py      # кнопки одобрения
└── storage/
    ├── repository.py    # SQLite CRUD
    └── models.py        # VideoJob dataclass
```

## Запуск

```powershell
cd "C:\Users\Иван Людоебов 14\video-publisher"

# Один раз — создать видео из первой темы в таблице
py -m video_publisher run-once

# Запустить планировщик (1 видео в 12:00 МСК)
py -m video_publisher serve

# Проверить статус задач
py -m video_publisher status
```

## Настройка

Создать `.env` по образцу `.env.example`:

```
TELEGRAM_BOT_TOKEN=...
TELEGRAM_OWNER_ID=...
OPENROUTER_API_KEY=...
ELEVENLABS_API_KEY=...
ELEVENLABS_VOICE_ID=...
OPENAI_API_KEY=...          # для Whisper
PEXELS_API_KEY=...
CREATOMATE_API_KEY=...
CREATOMATE_TEMPLATE_ID=...
YOUTUBE_CLIENT_ID=...
YOUTUBE_CLIENT_SECRET=...
GOOGLE_SHEETS_ID=...
GOOGLE_CREDENTIALS_JSON=...
```

## Бюджет (MVP без HeyGen)

| Статья | USD/мес |
|---|---|
| OpenRouter | $10–15 |
| ElevenLabs Creator | $22 |
| Creatomate Essential | $41 |
| Pexels | $0 |
| Whisper API | ~$1 |
| **ИТОГО** | **~$74–79 / 7 400–7 900 ₽** |

Стоимость одного ролика: ~$0.50–0.70 = **50–70 ₽**
