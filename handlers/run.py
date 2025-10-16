from aiogram import Router

from handlers.client import navigation, order_form, products
from handlers.admin import manage_orders, admin_login, manage_products


def get_router() -> Router:
	router = Router()
	router.include_router(navigation.router)
	router.include_router(order_form.router)
	router.include_router(products.router)
	router.include_router(admin_login.router)
	router.include_router(manage_orders.router)
	router.include_router(manage_products.router)
	return router
