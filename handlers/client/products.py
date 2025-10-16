from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

from database.db import get_product
from services.messages import format_product_card


router = Router()


@router.message(Command("product"))
async def product_by_id(message: Message):
	parts = (message.text or "").split()
	if len(parts) < 2 or not parts[1].isdigit():
		await message.answer("Использование: /product <id>")
		return
	pid = int(parts[1])
	prod = get_product(pid)
	if not prod:
		await message.answer("Товар не найден")
		return
	text = format_product_card(prod)
	await message.answer(text)