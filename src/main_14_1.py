""" Модуль ДЗ 14.1
    Определяет классы Product и Category
    При выполнении файла выполняется заданный проверочный код
"""

from typing import List

class Product:
    """Класс Товар: название, описание, цена в рублях и остаток в штуках
    Атрибуты:
        name (str): наименование товара
        description (str): описание товара
        price (float): цена в рублях c копейками
        quantity (int): количество товара в штуках
    """

    name: str
    description: str
    price: float
    quantity: int

    def __init__(self, name: str, description: str, price: float, quantity: int) -> None:
        self.name = name
        self.description = description
        self.price = float(price)
        self.quantity = int(quantity)

    def __repr__(self) -> str:
        return f"{self.name} {self.description} {self.price:.2f} руб. Остаток: {self.quantity} шт."


class Category:
    """Класс Категория товаров
    Атрибуты экземпляра:
        name (str): название категории
        description (str): описание категории
        products (List[Product]): список товаров категории
    Атрибуты класса:
        category_count (int): количество созданных категорий.
        product_count (int): суммарное количество товаров во всех категориях
    """

    name: str
    description: str
    products: List[Product]
    category_count: int = 0
    product_count: int = 0

    def __init__(self, name: str, description: str, products: List[Product]) -> None:
        if not isinstance(products, list):
            raise TypeError("products должен быть списком объектов Product")
        for product in products:
            if not isinstance(product, Product):
                raise TypeError(
                    f"В списке товаров категории должен быть объект Product, "
                    f"а получен объект {type(product).__name__}: {product!r}"
                )

        self.name = name
        self.description = description
        self.products = products
        Category.category_count += 1
        Category.product_count += len(products)


if __name__ == "__main__":

    product1 = Product("Samsung Galaxy S23 Ultra", "256GB, Серый цвет, 200MP камера", 180000.0, 5)
    product2 = Product("Iphone 15", "512GB, Gray space", 210000.0, 8)
    product3 = Product("Xiaomi Redmi Note 11", "1024GB, Синий", 31000.0, 14)

    print(product1.name)
    print(product1.description)
    print(product1.price)
    print(product1.quantity)

    print(product2.name)
    print(product2.description)
    print(product2.price)
    print(product2.quantity)

    print(product3.name)
    print(product3.description)
    print(product3.price)
    print(product3.quantity)

    category1 = Category("Смартфоны",
                         "Смартфоны, как средство не только коммуникации, но и получения дополнительных функций для удобства жизни",
                         [product1, product2, product3])

    print(category1.name == "Смартфоны")
    print(category1.description)
    print(len(category1.products))
    print(category1.category_count)
    print(category1.product_count)

    product4 = Product("55\" QLED 4K", "Фоновая подсветка", 123000.0, 7)
    category2 = Category("Телевизоры",
                         "Современный телевизор, который позволяет наслаждаться просмотром, станет вашим другом и помощником",
                         [product4])

    print(category2.name)
    print(category2.description)
    print(len(category2.products))
    print(category2.products)

    print(Category.category_count)
    print(Category.product_count)
