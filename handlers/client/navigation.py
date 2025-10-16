from aiogram import Router, F
from aiogram.filters import CommandStart
from aiogram.types import Message, CallbackQuery

from keyboards.main_menu import main_menu
from keyboards.category_kb import categories_kb, subcategories_kb, products_kb
from database.db import get_products


router = Router()


# Простое дерево категорий в памяти (можно вынести в БД)
CATEGORIES = [
	{"title": "Мебель", "subs": ["Диваны", "Стулья"]},
	{"title": "Кухня", "subs": ["Столы", "Шкафы"]},
]


@router.message(CommandStart())
async def on_start(message: Message):
	await message.answer(
		"Добро пожаловать! Выберите раздел:", reply_markup=main_menu()
	)


@router.message(F.text == "🛍 Каталог")
async def open_catalog(message: Message):
	items = [c["title"] for c in CATEGORIES]
	await message.answer("Выберите категорию:", reply_markup=categories_kb(items))


@router.message(F.text == "📝 Оформить заказ")
async def go_order(message: Message):
	await message.answer("Откройте форму командой /order")


@router.callback_query(F.data.startswith("cat:"))
async def open_subcategories(callback: CallbackQuery):
	cat_idx = int(callback.data.split(":")[1])
	cat = CATEGORIES[cat_idx]
	await callback.message.edit_text(
		f"Категория: {cat['title']}\nВыберите подкатегорию:",
		reply_markup=subcategories_kb(cat_idx, cat["subs"]),
	)
	await callback.answer()


@router.callback_query(F.data.startswith("sub:"))
async def open_products(callback: CallbackQuery):
	_, cat_id_str, sub_id_str = callback.data.split(":", 2)
	cat_id, sub_id = int(cat_id_str), int(sub_id_str)
	cat = CATEGORIES[cat_id]
	sub = cat["subs"][sub_id]
	# Получаем товары этой пары категория/подкатегория
	products = get_products(category=cat["title"], country=sub)
	await callback.message.edit_text(
		f"{cat['title']} → {sub}\nВыберите товар:",
		reply_markup=products_kb(cat_id, sub_id, products),
	)
	await callback.answer()


@router.callback_query(F.data.startswith("back:"))
async def go_back(callback: CallbackQuery):
	parts = callback.data.split(":")
	if parts[1] == "root":
		items = [c["title"] for c in CATEGORIES]
		await callback.message.edit_text(
			"Выберите категорию:", reply_markup=categories_kb(items)
		)
	elif parts[1] == "sub":
		cat_id = int(parts[2])
		cat = CATEGORIES[cat_id]
		await callback.message.edit_text(
			f"Категория: {cat['title']}\nВыберите подкатегорию:",
			reply_markup=subcategories_kb(cat_id, cat["subs"]),
		)
	await callback.answer()


@router.callback_query(F.data.startswith("prd:"))
async def open_product(callback: CallbackQuery):
	_, cat_id_str, sub_id_str, product_id_str = callback.data.split(":", 3)
	cat_id, sub_id, product_id = int(cat_id_str), int(sub_id_str), int(product_id_str)
	products = get_products(CATEGORIES[cat_id]["title"], CATEGORIES[cat_id]["subs"][sub_id])
	product = next((p for p in products if p["id"] == product_id), None)
	if not product:
		await callback.answer("Товар не найден", show_alert=True)
		return
	text = (
		f"{product['title']}\n"
		f"Цена: {product['price']}\n\n"
		f"{product['description']}"
	)
	await callback.message.edit_text(text)
	await callback.answer()