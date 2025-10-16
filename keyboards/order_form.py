from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


def confirm_keyboard() -> InlineKeyboardMarkup:
	return InlineKeyboardMarkup(
		inline_keyboard=[
			[
				InlineKeyboardButton(text="✅ Подтвердить", callback_data="order_confirm"),
				InlineKeyboardButton(text="❌ Отменить", callback_data="order_cancel"),
			]
		]
	)