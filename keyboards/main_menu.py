from aiogram.types import ReplyKeyboardMarkup, KeyboardButton


def main_menu() -> ReplyKeyboardMarkup:
	return ReplyKeyboardMarkup(
		keyboard=[
			[KeyboardButton(text="🛍 Каталог")],
			[KeyboardButton(text="📝 Оформить заказ")],
		],
		resize_keyboard=True,
	)