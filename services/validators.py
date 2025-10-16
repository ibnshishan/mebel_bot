import re
from typing import Optional

import phonenumbers


def normalize_text(value: Optional[str]) -> str:
	return (value or "").strip()


def validate_required(value: Optional[str]) -> bool:
	return bool(normalize_text(value))


def validate_phone(value: str) -> bool:
	text = normalize_text(value)
	if not text:
		return False
	# Попробуем распарсить через phonenumbers; допустим без кода страны как KZ/RU
	for region in ("KZ", "RU", None):
		try:
			num = phonenumbers.parse(text, region) if region else phonenumbers.parse(text)
			if phonenumbers.is_possible_number(num) and phonenumbers.is_valid_number(num):
				return True
		except Exception:
			continue
	# Fallback: простая проверка на 10-15 цифр
	return bool(re.fullmatch(r"\+?\d{10,15}", text))