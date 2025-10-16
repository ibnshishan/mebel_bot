from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

from database.db import create_product, delete_product, update_product

try:
	from config import ADMIN_PASSWORD
except Exception:
	ADMIN_PASSWORD = None


router = Router()


def _check_pass(s: str) -> bool:
	return bool(ADMIN_PASSWORD) and s == ADMIN_PASSWORD


@router.message(Command("add_product"))
async def add_product_cmd(message: Message):
	payload = (message.text or "")[len("/add_product"):].strip()
	try:
		passwd, category, sub, title, price, description = [p.strip() for p in payload.split("|", 5)]
		if not _check_pass(passwd):
			raise ValueError("bad pass")
		pid = create_product(category, sub, title, description, price, photo=None, in_stock=True)
		await message.answer(f"Добавлен товар #{pid}")
	except Exception:
		await message.answer("Формат: /add_product <pass>|category|sub|title|price|description")


@router.message(Command("del_product"))
async def del_product_cmd(message: Message):
	payload = (message.text or "")[len("/del_product"):].strip()
	try:
		passwd, pid = [p.strip() for p in payload.split("|", 1)]
		if not _check_pass(passwd):
			raise ValueError("bad pass")
		delete_product(int(pid))
		await message.answer("Удалено")
	except Exception:
		await message.answer("Формат: /del_product <pass>|id")


@router.message(Command("edit_product"))
async def edit_product_cmd(message: Message):
	payload = (message.text or "")[len("/edit_product"):].strip()
	try:
		passwd, pid, assignments = [p.strip() for p in payload.split("|", 2)]
		if not _check_pass(passwd):
			raise ValueError("bad pass")
		changes = {}
		for part in assignments.split(","):
			k, v = [x.strip() for x in part.split("=", 1)]
			if k == "in_stock":
				v = v.lower() in ("1", "true", "yes", "+")
			changes[k] = v
		update_product(int(pid), **changes)
		await message.answer("Обновлено")
	except Exception:
		await message.answer("Формат: /edit_product <pass>|id|field=value[,field=value]")
