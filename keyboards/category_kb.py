from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


def categories_kb(items: list[str]) -> InlineKeyboardMarkup:
	rows = [[InlineKeyboardButton(text=title, callback_data=f"cat:{idx}")]
		for idx, title in enumerate(items)]
	return InlineKeyboardMarkup(inline_keyboard=rows)


def subcategories_kb(cat_id: int, items: list[str]) -> InlineKeyboardMarkup:
	rows = [[InlineKeyboardButton(text=title, callback_data=f"sub:{cat_id}:{idx}")]
		for idx, title in enumerate(items)]
	rows.append([InlineKeyboardButton(text="⬅️ Назад", callback_data=f"back:root")])
	return InlineKeyboardMarkup(inline_keyboard=rows)


def products_kb(cat_id: int, sub_id: int, items: list[dict]) -> InlineKeyboardMarkup:
	rows = [[InlineKeyboardButton(text=p["title"], callback_data=f"prd:{cat_id}:{sub_id}:{p['id']}")]
		for p in items]
	rows.append([InlineKeyboardButton(text="⬅️ Назад", callback_data=f"back:sub:{cat_id}")])
	return InlineKeyboardMarkup(inline_keyboard=rows)