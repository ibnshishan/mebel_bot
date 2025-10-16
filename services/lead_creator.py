from typing import Dict, Any

from database.db import create_order


def create_order_lead(user_id: int, name: str, phone: str, comment: str) -> Dict[str, Any]:
	order_id = create_order(user_id=user_id, name=name, phone=phone, comment=comment)
	return {
		"id": order_id,
		"user_id": user_id,
		"name": name,
		"phone": phone,
		"comment": comment,
		"status": "new",
	}