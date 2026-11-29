"""простой вариант parser_14_1.py
   без проверок и без обработки ошибок
   Читает data/products.json и создаёт
   объекты классов Product и Category
   из модуля main_14_1.
"""

import json
from pathlib import Path

from main_14_1 import Category, Product

# Файл с данными по умолчанию.
DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "products.json"


def create_product(data: dict) -> Product:
    """Один словарь JSON -> объект Product"""
    return Product(data["name"], data["description"], data["price"], data["quantity"])


def create_category(data: dict) -> Category:
    """Один словарь JSON -> объект Category со списком объектов Product"""
    products = [create_product(product) for product in data["products"]]
    return Category(data["name"], data["description"], products)


def read_and_create(file_path=DATA_FILE) -> list:
    """Читает файл JSON и создает объекты классов Product и Category
    Аргументы:
        file_path: путь к JSON-файлу (str или Path); по умолчанию data/products.json
    Возвращает:
        list: список объектов Category
    """
    with open(file_path, "r", encoding="utf-8") as json_file:
        data = json.load(json_file)

    return [create_category(category) for category in data]


if __name__ == "__main__":

    categories = read_and_create()

    for category in categories:
        print(category.name, "-", category.description)
        for product in category.products:
            print(f"    {product.name}: {product.price} руб., {product.quantity} шт.")

    print("Категорий:", Category.category_count)
    print("Товаров:", Category.product_count)
