from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext

from states.order_states import OrderForm
from services.validators import validate_required, validate_phone, normalize_text
from services.lead_creator import create_order_lead
from utils.notifier import notify_managers

from keyboards.order_form import confirm_keyboard

router = Router()


@router.message(Command("order"))
async def start_order_form(message: Message, state: FSMContext):
	await state.set_state(OrderForm.name)
	await message.answer("Введите ваше имя:")


@router.message(OrderForm.name)
async def process_name(message: Message, state: FSMContext):
	name = normalize_text(message.text)
	if not validate_required(name):
		await message.answer("Имя обязательно. Пожалуйста, введите имя:")
		return
	await state.update_data(name=name)
	await state.set_state(OrderForm.phone)
	await message.answer("Введите номер телефона (с кодом страны):")


@router.message(OrderForm.phone)
async def process_phone(message: Message, state: FSMContext):
	phone = normalize_text(message.text)
	if not validate_phone(phone):
		await message.answer("Неверный телефон. Укажите номер в формате +7XXXXXXXXXX:")
		return
	await state.update_data(phone=phone)
	await state.set_state(OrderForm.comment)
	await message.answer("Комментарий к заказу (можно пропустить, отправив '-' ): ")


@router.message(OrderForm.comment)
async def process_comment(message: Message, state: FSMContext):
	comment_raw = normalize_text(message.text)
	comment = "" if comment_raw == "-" else comment_raw
	await state.update_data(comment=comment)
	data = await state.get_data()
	text = (
		"Проверьте данные:\n"
		f"Имя: {data.get('name')}\n"
		f"Телефон: {data.get('phone')}\n"
		f"Комментарий: {data.get('comment') or '—'}\n\n"
		"Подтвердить отправку?"
	)
	await state.set_state(OrderForm.confirm)
	await message.answer(text, reply_markup=confirm_keyboard())


@router.callback_query(OrderForm.confirm, F.data == "order_confirm")
async def confirm_order(callback: CallbackQuery, state: FSMContext):
	data = await state.get_data()
	order = create_order_lead(
		user_id=callback.from_user.id,
		name=data.get("name", ""),
		phone=data.get("phone", ""),
		comment=data.get("comment", ""),
	)
	await callback.message.edit_text("✅ Заявка отправлена! Наш менеджер свяжется с вами.")

	# Уведомим менеджеров (если настроены)
	manager_ids = []
	try:
		from config import MANAGER_IDS  # type: ignore
		if isinstance(MANAGER_IDS, (list, tuple)):
			manager_ids = [int(x) for x in MANAGER_IDS]
	except Exception:
		manager_ids = []
	if manager_ids:
		await notify_managers(callback.bot, order, manager_ids)

	await state.clear()
	await callback.answer()


@router.callback_query(OrderForm.confirm, F.data == "order_cancel")
async def cancel_order(callback: CallbackQuery, state: FSMContext):
	await state.clear()
	await callback.message.edit_text("❌ Отменено. Вы можете начать заново командой /order")
	await callback.answer()