"""Модуль ДЗ 14.2
Определяет классы Product и Category
При выполнении файла выполняется заданный проверочный код
"""

from typing import List


class Product:
    """Класс товара.
    Атрибуты экземпляра:
        name (str): название товара
        description (str): описание товара
        quantity (int): количество товара в наличии
        __price (float): приватный атрибут цены
    """

    name: str
    description: str
    quantity: int

    def __init__(
        self, name: str, description: str, price: float, quantity: int
    ) -> None:
        self.name = name
        self.description = description
        self.__price = price  # приватный атрибут цены
        self.quantity = quantity

    @classmethod
    def new_product(
        cls, product_data: dict, products: List["Product"] = None
    ) -> "Product":
        """Создаёт объект Product из словаря с данными товара.
        Если в списке products уже есть товар с таким же названием,
        количество складывается, а цена выбирается наибольшая
        """
        if products:
            for product in products:
                if product.name == product_data["name"]:
                    product.quantity += product_data["quantity"]
                    if product.price < product_data["price"]:
                        product.price = product_data["price"]
                    return product

        return cls(
            product_data["name"],
            product_data["description"],
            product_data["price"],
            product_data["quantity"],
        )

    @property
    def price(self) -> float:
        """Геттер приватного атрибута цены"""
        return self.__price

    @price.setter
    def price(self, new_price: float) -> None:
        """Сеттер цены: проверяет, что цена положительная, и запрашивает
        подтверждение при понижении цены"""
        if new_price <= 0:
            print("Цена не должна быть нулевая или отрицательная")
            return

        if new_price < self.__price:
            try:
                answer = input(
                    f"Понизить цену с {self.__price:.2f} до {new_price:.2f}? (y/n): "
                )
            except EOFError:
                answer = "n"
            if answer.strip().lower() != "y":
                return

        self.__price = new_price

    def __str__(self):
        return f"{self.name}, {self.price:.2f} руб. Остаток: {self.quantity} шт."


class Category:
    """Класс Категория товаров
    Атрибуты экземпляра:
        name (str): название категории
        description (str): описание категории
        __products (List[Product]): приватный список товаров категории;
            извне доступен только через свойство products и метод add_product
    Атрибуты класса:
        category_count (int): количество созданных категорий.
        product_count (int): суммарное количество товаров во всех категориях
    """

    name: str
    description: str
    products: List["Product"]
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
        self.__products = products  # приватный список товаров
        Category.category_count += 1
        Category.product_count += len(products)

    def add_product(self, product: Product) -> None:
        """Добавляет объект Product в приватный список товаров категории"""
        if not isinstance(product, Product):
            raise TypeError(
                f"В список товаров категории можно добавить объект Product, "
                f"а получен объект {type(product).__name__}: {product!r}"
            )

        self.__products.append(product)
        Category.product_count += 1

    @property
    def products(self) -> str:
        """Геттер приватного списка товаров: строка со всеми товарами"""
        return "".join(
            f"{product.name}, {product.price:.2f} руб. "
            f"Остаток: {product.quantity} шт.\n"
            for product in self.__products
        )


if __name__ == "__main__":
    product1 = Product(
        "Samsung Galaxy S23 Ultra", "256GB, Серый цвет, 200MP камера", 180000.0, 5
    )
    product2 = Product("Iphone 15", "512GB, Gray space", 210000.0, 8)
    product3 = Product("Xiaomi Redmi Note 11", "1024GB, Синий", 31000.0, 14)

    category1 = Category(
        "Смартфоны",
        "Смартфоны, как средство не только коммуникации, но и получения дополнительных функций для удобства жизни",
        [product1, product2, product3],
    )

    print(category1.products)
    product4 = Product('55" QLED 4K', "Фоновая подсветка", 123000.0, 7)
    category1.add_product(product4)
    print(category1.products)
    print(category1.product_count)

    new_product = Product.new_product(
        {
            "name": "Samsung Galaxy S23 Ultra",
            "description": "256GB, Серый цвет, 200MP камера",
            "price": 180000.0,
            "quantity": 5,
        }
    )
    print(new_product.name)
    print(new_product.description)
    print(new_product.price)
    print(new_product.quantity)

    new_product.price = 800
    print(new_product.price)

    new_product.price = -100
    print(new_product.price)
    new_product.price = 0
    print(new_product.price)
