from typing import Iterable, Mapping

from aiogram import Bot


def _format_order_text(order: Mapping) -> str:
	name = order.get("name", "-")
	phone = order.get("phone", "-")
	comment = order.get("comment", "") or "—"
	order_id = order.get("id", "?")
	return (
		f"🆕 Новая заявка #{order_id}\n"
		f"Имя: {name}\n"
		f"Телефон: {phone}\n"
		f"Комментарий: {comment}"
	)


async def notify_managers(bot: Bot, order: Mapping, manager_ids: Iterable[int]):
	text = _format_order_text(order)
	for chat_id in manager_ids:
		try:
			await bot.send_message(chat_id=chat_id, text=text)
		except Exception:
			# Игнорируем ошибки доставки отдельным менеджерам
			pass