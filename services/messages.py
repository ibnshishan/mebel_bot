from typing import Mapping


def format_product_card(product: Mapping) -> str:
	return (
		f"{product['title']}\n"
		f"Цена: {product['price']}\n\n"
		f"{product['description']}"
	)