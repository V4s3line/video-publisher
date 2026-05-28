"""Обработчики кнопок Telegram: одобрить / отклонить / доработать."""
import asyncio
from aiogram import Router, F
from aiogram.types import CallbackQuery
from ..storage.models import VideoStatus

router = Router()

# Callback-данные формата: "approve:42", "reject:42", "rework:42"

@router.callback_query(F.data.startswith("approve:"))
async def on_approve(callback: CallbackQuery, publish_callback):
    job_id = int(callback.data.split(":")[1])
    await callback.answer("Публикую...")
    await callback.message.edit_reply_markup(reply_markup=None)
    asyncio.create_task(publish_callback(job_id))


@router.callback_query(F.data.startswith("reject:"))
async def on_reject(callback: CallbackQuery, reject_callback):
    job_id = int(callback.data.split(":")[1])
    await callback.answer("Отклонено.")
    await callback.message.edit_text(
        callback.message.text + "\n\n❌ Отклонено",
        reply_markup=None,
    )
    await reject_callback(job_id)


@router.callback_query(F.data.startswith("rework:"))
async def on_rework(callback: CallbackQuery, rework_callback):
    job_id = int(callback.data.split(":")[1])
    await callback.answer("Отправлено на доработку.")
    await callback.message.edit_text(
        callback.message.text + "\n\n🔄 На доработку",
        reply_markup=None,
    )
    await rework_callback(job_id)
