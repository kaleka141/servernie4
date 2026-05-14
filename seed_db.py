"""seed_db.py — добавляет две тестовые записи в таблицу products."""
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from app.database import SessionLocal
from app.models import Product


def seed():
    db = SessionLocal()
    try:
        if db.query(Product).count() == 0:
            db.add(Product(title="Laptop", price=999.99, count=5,
                           description="Powerful 15-inch laptop"))
            db.add(Product(title="Mouse", price=29.99, count=50,
                           description="Wireless ergonomic mouse"))
            db.commit()
            print("Seeded 2 products.")
        else:
            print("DB already has data, skipping seed.")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
