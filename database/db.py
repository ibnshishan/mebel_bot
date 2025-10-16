import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "app.sqlite3"


def get_connection():
	return sqlite3.connect(str(DB_PATH))


def init_db():
	with get_connection() as conn:
		cur = conn.cursor()
		cur.execute(
			"""
			CREATE TABLE IF NOT EXISTS products (
				id INTEGER PRIMARY KEY AUTOINCREMENT,
				category TEXT,
				country TEXT,
				title TEXT,
				description TEXT,
				price TEXT,
				photo TEXT,
				in_stock INTEGER DEFAULT 1
			);
			"""
		)
		cur.execute(
			"""
			CREATE TABLE IF NOT EXISTS leads (
				id INTEGER PRIMARY KEY AUTOINCREMENT,
				name TEXT,
				phone TEXT,
				product TEXT,
				comment TEXT,
				created TIMESTAMP DEFAULT CURRENT_TIMESTAMP
			);
			"""
		)
		cur.execute(
			"""
			CREATE TABLE IF NOT EXISTS orders (
				id INTEGER PRIMARY KEY AUTOINCREMENT,
				user_id INTEGER,
				name TEXT NOT NULL,
				phone TEXT NOT NULL,
				comment TEXT,
				status TEXT DEFAULT 'new',
				created TIMESTAMP DEFAULT CURRENT_TIMESTAMP
			);
			"""
		)
		conn.commit()


def get_products(category: str, country: str):
	with get_connection() as conn:
		cur = conn.cursor()
		cur.execute(
			"SELECT id, title, description, price, photo, in_stock FROM products WHERE category=? AND country=?",
			(category, country),
		)
		rows = cur.fetchall()
		return [
			{
				"id": r[0],
				"title": r[1],
				"description": r[2],
				"price": r[3],
				"photo": r[4],
				"in_stock": bool(r[5]),
			}
			for r in rows
		]


def create_product(category: str, country: str, title: str, description: str, price: str, photo: str | None = None, in_stock: bool = True) -> int:
	with get_connection() as conn:
		cur = conn.cursor()
		cur.execute(
			"INSERT INTO products (category, country, title, description, price, photo, in_stock) VALUES (?, ?, ?, ?, ?, ?, ?)",
			(category, country, title, description, price, photo or "", 1 if in_stock else 0),
		)
		conn.commit()
		return cur.lastrowid


def update_product(product_id: int, **fields):
	if not fields:
		return
	allowed = {"category", "country", "title", "description", "price", "photo", "in_stock"}
	updates = [(k, v) for k, v in fields.items() if k in allowed]
	if not updates:
		return
	set_clause = ", ".join([f"{k} = ?" for k, _ in updates])
	values = [1 if (k == "in_stock" and isinstance(v, bool)) else v for k, v in updates]
	values.append(product_id)
	with get_connection() as conn:
		cur = conn.cursor()
		cur.execute(f"UPDATE products SET {set_clause} WHERE id = ?", values)
		conn.commit()


def delete_product(product_id: int):
	with get_connection() as conn:
		cur = conn.cursor()
		cur.execute("DELETE FROM products WHERE id = ?", (product_id,))
		conn.commit()


def get_product(product_id: int):
	with get_connection() as conn:
		cur = conn.cursor()
		cur.execute(
			"SELECT id, category, country, title, description, price, photo, in_stock FROM products WHERE id = ?",
			(product_id,),
		)
		row = cur.fetchone()
		if not row:
			return None
		return {
			"id": row[0],
			"category": row[1],
			"country": row[2],
			"title": row[3],
			"description": row[4],
			"price": row[5],
			"photo": row[6],
			"in_stock": bool(row[7]),
		}


def add_lead(name: str, phone: str, product: str, comment: str):
	with get_connection() as conn:
		cur = conn.cursor()
		cur.execute(
			"INSERT INTO leads (name, phone, product, comment) VALUES (?, ?, ?, ?)",
			(name, phone, product, comment),
		)
		conn.commit()


def create_order(user_id: int, name: str, phone: str, comment: str):
	with get_connection() as conn:
		cur = conn.cursor()
		cur.execute(
			"INSERT INTO orders (user_id, name, phone, comment) VALUES (?, ?, ?, ?)",
			(user_id, name, phone, comment),
		)
		conn.commit()
		return cur.lastrowid


def list_orders(limit: int = 50):
	with get_connection() as conn:
		cur = conn.cursor()
		cur.execute(
			"SELECT id, user_id, name, phone, comment, status, created FROM orders ORDER BY id DESC LIMIT ?",
			(limit,),
		)
		rows = cur.fetchall()
		return [
			{
				"id": r[0],
				"user_id": r[1],
				"name": r[2],
				"phone": r[3],
				"comment": r[4],
				"status": r[5],
				"created": r[6],
			}
			for r in rows
		]


def update_order_status(order_id: int, status: str):
	with get_connection() as conn:
		cur = conn.cursor()
		cur.execute(
			"UPDATE orders SET status=? WHERE id=?",
			(status, order_id),
		)
		conn.commit()


if __name__ == "__main__":
	init_db()
	print("DB initialized at", DB_PATH)


