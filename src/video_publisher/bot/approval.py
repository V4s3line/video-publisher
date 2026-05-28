"""Telegram-бот для отправки видео на одобрение и обработки ответа."""
import asyncio
from aiogram import Bot, Dispatcher
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, FSInputFile
from aiogram.client.default import DefaultBotProperties
from .handlers import router


def build_keyboard(job_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="✅ Опубликовать", callback_data=f"approve:{job_id}"),
        InlineKeyboardButton(text="❌ Отклонить",    callback_data=f"reject:{job_id}"),
        InlineKeyboardButton(text="🔄 Доработать",   callback_data=f"rework:{job_id}"),
    ]])


class ApprovalBot:
    def __init__(self, token: str, owner_id: int):
        self.bot = Bot(token=token, default=DefaultBotProperties(parse_mode="HTML"))
        self.dp = Dispatcher()
        self.owner_id = owner_id
        self._publish_cb = None
        self._reject_cb = None
        self._rework_cb = None

    def set_callbacks(self, publish_cb, reject_cb, rework_cb):
        self._publish_cb = publish_cb
        self._reject_cb = reject_cb
        self._rework_cb = rework_cb
        self.dp.include_router(router)

        # Внедряем колбеки в хендлеры через middleware
        self.dp.callback_query.middleware(self._inject_callbacks)

    async def _inject_callbacks(self, handler, event, data):
        data["publish_callback"] = self._publish_cb
        data["reject_callback"] = self._reject_cb
        data["rework_callback"] = self._rework_cb
        return await handler(event, data)

    async def send_for_approval(self, job_id: int, video_path: str, script_text: str, topic: str) -> int:
        caption = (
            f"<b>Тема:</b> {topic}\n\n"
            f"<b>Сценарий:</b>\n{script_text[:800]}{'...' if len(script_text) > 800 else ''}"
        )
        msg = await self.bot.send_video(
            chat_id=self.owner_id,
            video=FSInputFile(video_path),
            caption=caption,
            reply_markup=build_keyboard(job_id),
        )
        return msg.message_id

    async def notify(self, text: str):
        await self.bot.send_message(self.owner_id, text)

    async def start_polling(self):
        await self.dp.start_polling(self.bot, allowed_updates=["callback_query"])
