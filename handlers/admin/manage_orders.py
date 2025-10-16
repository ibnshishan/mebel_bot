from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton

from database.db import list_orders, update_order_status


router = Router()


def _status_kb(order_id: int) -> InlineKeyboardMarkup:
	return InlineKeyboardMarkup(
		inline_keyboard=[
			[
				InlineKeyboardButton(text="🆕 new", callback_data=f"order:{order_id}:new"),
				InlineKeyboardButton(text="🚧 in_progress", callback_data=f"order:{order_id}:in_progress"),
			],
			[
				InlineKeyboardButton(text="✅ done", callback_data=f"order:{order_id}:done"),
				InlineKeyboardButton(text="❌ cancelled", callback_data=f"order:{order_id}:cancelled"),
			],
		]
	)


@router.message(Command("orders"))
async def admin_list_orders(message: Message):
	orders = list_orders(limit=20)
	if not orders:
		await message.answer("Заявок нет.")
		return
	for o in orders:
		text = (
			f"#{o['id']} | {o['created']}\n"
			f"Статус: {o['status']}\n"
			f"Имя: {o['name']}\n"
			f"Телефон: {o['phone']}\n"
			f"Комментарий: {o['comment'] or '—'}"
		)
		await message.answer(text, reply_markup=_status_kb(o["id"]))


@router.callback_query(F.data.startswith("order:"))
async def admin_change_status(callback: CallbackQuery):
	try:
		_, order_id_str, status = callback.data.split(":", 2)
		order_id = int(order_id_str)
		update_order_status(order_id, status)
		await callback.answer("Статус обновлён")
		old = callback.message.text
		lines = old.split("\n")
		if lines and len(lines) > 1 and lines[1].startswith("Статус:"):
			lines[1] = f"Статус: {status}"
			await callback.message.edit_text("\n".join(lines), reply_markup=_status_kb(order_id))
	except Exception:
		await callback.answer("Ошибка данных", show_alert=True)

