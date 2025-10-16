from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

try:
	from config import ADMIN_PASSWORD
except Exception:
	ADMIN_PASSWORD = None


router = Router()


@router.message(Command("admin"))
async def admin_help(message: Message):
	text = (
		"Админ-панель:\n"
		"/add_product <pass>|category|sub|title|price|description\n"
		"/del_product <pass>|id\n"
		"/edit_product <pass>|id|field=value[,field=value]"
	)
	# Отключаем Markdown, чтобы '_' не ломали разметку
	await message.answer(text, parse_mode=None)