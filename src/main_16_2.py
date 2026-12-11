"""
Модуль ДЗ 16.2

Общая архитектура классов:
    BaseProduct (ABC)   - абстрактный базовый класс товаров: общие атрибуты
        (name, description, price, quantity), абстрактные свойство price,
        __str__, __add__ и фабричный метод new_product
    InfoMixin           - класс-миксин: печатает в консоль сообщение о создании
        объекта (класс и параметры) через __repr__ и вызывает super().__new__
    Product(InfoMixin, BaseProduct) - основной класс товара
    Smartphone, LawnGrass - наследники только Product (по условию)
    BaseEntity (ABC)    - абстрактный общий предок для Category и Order
    Category, Order     - наследники BaseEntity; Order хранит один товар,
        его количество и итоговую стоимость
Цепочка наследования Product: Product -> (InfoMixin, BaseProduct) -> ABC;
миксин указан ПЕРЕД основным классом, его конструктор __new__ вызывает
super().__new__(cls) и печатает класс и параметры создаваемого объекта.

Код классов Product и Category взят из модуля ДЗ 15.1 и изменён только в
строках определения классов (добавлены родительские классы); код наследников
из ДЗ 16.1 оставлен без изменений.
При выполнении файла выполняется заданный проверочный код.
"""

from abc import ABC, abstractmethod
from typing import List

# вставлен код из модуля ДЗ 15.1 в неизменном виде за исключением строки определения
# класса Product как дочернего новому классу базового продукта, чтобы избежать
# лишних импортов и правки файлов предыдущих заданий

# """Модуль ДЗ 15.1
# Определяет классы Product и Category, а также вспомогательный класс-итератор
# ProductIterator для перебора товаров одной категории
# При выполнении файла выполняется заданный проверочный код
# """


class BaseProduct(ABC):
    """Абстрактный базовый класс товара: общая функциональность всех продуктов.
    Атрибуты экземпляра (общие для любого товара):
        name (str): название товара
        description (str): описание товара
        quantity (int): количество товара в наличии
        price (float): цена товара (в наследниках - свойство над приватным атрибутом)
    Обязателен для реализации в наследниках:
        price: свойство-цена (геттер + сеттер с проверками)
        __str__: строковое представление товара
        __add__: сложение стоимости двух товаров
        new_product: фабричный метод создания товара из словаря
    """

    name: str
    description: str
    quantity: int
    price: float

    @classmethod
    @abstractmethod
    def new_product(cls, product_data: dict, products: List["BaseProduct"] = None):
        """Создаёт объект товара из словаря с данными товара"""
        raise NotImplementedError

    @property
    @abstractmethod
    def price(self) -> float:
        """Цена товара"""
        raise NotImplementedError

    @price.setter
    @abstractmethod
    def price(self, new_price: float) -> None:
        """Установка цены товара"""
        raise NotImplementedError

    @abstractmethod
    def __str__(self) -> str:
        """Строковое представление товара"""
        raise NotImplementedError

    @abstractmethod
    def __add__(self, other) -> float:
        """Сложение двух товаров: суммарная стоимость (цена * количество)"""
        raise NotImplementedError


class InfoMixin:
    """Класс-миксин: при создании объекта печатает в консоль сообщение о том,
    от какого класса и с какими параметрами он создан, например:
        Создан объект: Product('Продукт1', 'Описание продукта', 1200, 10)
    Конструктор здесь реализован в __new__, а не в __init__: __new__ вызывается
    всегда, даже если в классе есть собственный __init__ без super(), поэтому
    печать срабатывает и для Product, и для его наследников. Аргументы выводятся
    через встроенный repr(), то есть классам, которые берут этот миксин, нужен
    корректный магический метод __repr__ (для Product он не переопределён,
    поэтому параметры печатаются как литералы, а сам объект - стандартным
    <main_16_2.Product object at 0x...>).
    Миксин стоит ПЕРЕД основным классом в списке родителей, сам ничего не меняет
    в аргументах и передаёт их дальше по цепочке MRO через super().
    """

    def __new__(cls, *args, **kwargs):
        """Создаёт экземпляр, печатает класс и параметры и отдаёт объект дальше"""
        instance = super().__new__(cls)
        parts = [repr(argument) for argument in args]
        parts += [f"{name}={value!r}" for name, value in kwargs.items()]
        print(f"Создан объект: {cls.__name__}({', '.join(parts)})")
        return instance

    def __init__(self, *args, **kwargs) -> None:
        """Инициализация миксина не меняет аргументы и зовёт следующего
        родителя по MRO; нужна на случай, когда класс не переопределяет __init__
        """
        super().__init__(*args, **kwargs)


class Product(InfoMixin, BaseProduct):
    """Класс товара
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
        """Сеттер цены проверяет, что цена положительная, и запрашивает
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

    def __add__(self, other):
        """Складывает два объекта Product и возвращает суммарную стоимость
        всех товаров на складе у обоих объектов (цена * количество)"""
        if not isinstance(other, Product):
            raise TypeError(
                f"Складывать можно только объекты класса Product, "
                f"а получен объект {type(other).__name__}: {other!r}"
            )

        return self.price * self.quantity + other.price * other.quantity


class BaseEntity(ABC):
    """Абстрактный базовый класс для сущностей со схожими свойствами
    (категория товаров и заказ): название и описание.
    Атрибуты экземпляра (общие):
        name (str): название сущности
        description (str): описание сущности
    Обязателен для реализации в наследниках:
        __str__: строковое представление сущности
    """

    name: str
    description: str

    @abstractmethod
    def __str__(self) -> str:
        """Строковое представление сущности"""
        raise NotImplementedError


class Category(BaseEntity):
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
        """Геттер приватного списка товаров: строка со всеми товарами.
        Строковое представление каждого товара берётся из __str__ класса Product
        """
        return "".join(f"{product}\n" for product in self.__products)

    def _get_products(self) -> List[Product]:
        """Служебный доступ к приватному списку товаров, нужен итератору категории"""
        return self.__products

    def __iter__(self) -> "ProductIterator":
        """Позволяет перебирать товары категории в цикле for"""
        return ProductIterator(self)

    def __str__(self):
        """Строковое представление категории- название и суммарное количество
        всех товаров категории на складе"""
        total_quantity = 0
        for product in self.__products:
            total_quantity += product.quantity

        return f"{self.name}, количество продуктов: {total_quantity} шт."


class Order(BaseEntity):
    """Класс Заказ: в заказе может быть указан только один товар.
    Атрибуты экземпляра (наследуются от BaseEntity):
        name (str): название заказа
        description (str): описание заказа
    Атрибуты экземпляра (собственные):
        __product (Product): приватный атрибут купленного товара;
            доступен через свойство product
        __product_count (int): приватный атрибут количества купленного товара;
            доступен только через свойство product_count
    Свойства:
        product_count (int): количество товара (только чтение)
        total_cost (float): итоговая стоимость заказа (цена * количество)
    """

    name: str
    description: str

    def __init__(
        self, name: str, description: str, product: Product, product_count: int
    ) -> None:
        if not isinstance(product, Product):
            raise TypeError(
                f"В заказе может быть указан объект Product или его наследник, "
                f"а получен объект {type(product).__name__}: {product!r}"
            )
        if not isinstance(product_count, int) or product_count <= 0:
            raise TypeError(
                "Количество товара в заказе должно быть положительным целым числом"
            )

        self.name = name
        self.description = description
        self.__product = product  # приватный атрибут товара
        self.__product_count = product_count  # приватный атрибут количества

    @property
    def product(self) -> Product:
        """Геттер приватного атрибута товара"""
        return self.__product

    @property
    def product_count(self) -> int:
        """Геттер приватного атрибута количества: изменить извне нельзя"""
        return self.__product_count

    @property
    def total_cost(self) -> float:
        """Итоговая стоимость заказа: цена товара умноженная на его количество"""
        return self.__product.price * self.__product_count

    def __str__(self):
        """Строка заказа: товар, количество и итоговая стоимость"""
        return (
            f"{self.name}, Товар: {self.__product.name} - {self.__product_count} шт., "
            f"Итоговая стоимость: {self.total_cost:.2f} руб."
        )


class ProductIterator:
    """Вспомогательный класс для перебора товаров одной категории.
    Принимает на вход объект Category и поочерёдно возвращает товары
    из её приватного списка товаров.
    Атрибуты экземпляра:
        __category (Category): категория, товары которой перебираются
        __index (int): индекс следующего товара в списке категории
    """

    def __init__(self, category: Category) -> None:
        if not isinstance(category, Category):
            raise TypeError(
                f"Итератор принимает объект Category, "
                f"а получен объект {type(category).__name__}: {category!r}"
            )

        self.__category = category
        self.__index = 0

    def __iter__(self) -> "ProductIterator":
        """Возвращает сам итератор чтобы его можно было использовать в цикле for"""
        return self

    def __next__(self) -> Product:
        """Возвращает очередной товар категории, после последнего StopIteration"""
        products = self.__category._get_products()
        if self.__index >= len(products):
            raise StopIteration

        product = products[self.__index]
        self.__index += 1
        return product


# вставлен код из модуля ДЗ 16.1 в неизменном виде
# чтобы избежать лишних импортов и правки файлов предыдущих заданий

# """
# Модуль ДЗ 16.1
# Определены два класса наследника класса Product из ДЗ 15.1:
# Smartphone
# LawnGrass
# Общие атрибуты (name, description, price, quantity) и методы (price, __str__,
# __add__, new_product) остаются в классе родителе, наследники описывают только свои поля
# Файл main_15_1.py не изменён, доработка Product.__add__ и Category.add_product
# выполнена здесь заменой только двух методов, без копирования кода всего класса
# Product.__add__ складывает только объекты одного класса (проверка через type()),
# Category.add_product принимает только Product и его наследников (проверка isinstance)
# При выполнении файла выполняется заданный проверочный код
# """


#  доработка Product.__add__: складывать можно только товары одного класса


def product_add(self, other) -> float:
    """
    Складывает два товара одного класса: суммарная стоимость всех товаров
    на складе у обоих объектов (цена * количество).
    Для ограничения типов используется type(): Smartphone и LawnGrass между
    собой и с базовым Product не складываются
    """
    if type(self) is not type(other):
        raise TypeError(
            f"Складывать можно только объекты одного класса товаров, "
            f"а складываются {type(self).__name__} и {type(other).__name__}: {other!r}"
        )
    return self.price * self.quantity + other.price * other.quantity


Product.__add__ = product_add  # в Product заменён только один метод


#  доработка Category.add_product: добавлять можно только Product и наследников


def category_add_product(self, product: Product) -> None:
    """
    Добавляет товар в список товаров категории
    Проверка через isinstance: подходят объект Product и его наследники,
    любой другой объект добавлять нельзя
    """
    if not isinstance(product, Product):
        raise TypeError(
            f"В список товаров категории можно добавить объект Product "
            f"или его наследника, а получен объект {type(product).__name__}: {product!r}"
        )
    self._Category__products.append(
        product
    )  # приватный список Category: имя искажается именем класса Category
    Category.product_count += 1


Category.add_product = category_add_product  # в Category заменён только один метод


class Smartphone(Product):
    """Класс смартфон - наследник Product
    Атрибуты экземпляра (унаследованы от Product):
        name (str) название товара
        description (str) описание товара
        quantity (int) количество товара в наличии
        __price (float) приватный атрибут цены
    Атрибуты экземпляра (собственные):
        efficiency (float) производительность
        model (str) модель
        memory (int) объём встроенной памяти
        color (str) цвет
    """

    efficiency: float
    model: str
    memory: int
    color: str

    def __init__(
        self,
        name: str,
        description: str,
        price: float,
        quantity: int,
        efficiency: float,
        model: str,
        memory: int,
        color: str,
    ) -> None:
        super().__init__(
            name, description, price, quantity
        )  # общие атрибуты задаёт родитель
        self.efficiency = efficiency
        self.model = model
        self.memory = memory
        self.color = color


class LawnGrass(Product):
    """Класс трава газонная - наследник Product
    Атрибуты экземпляра (унаследованы от Product):
        name (str) название товара
        description (str) описание товара
        quantity (int) количество товара в наличии
        __price (float) приватный атрибут цены
    Атрибуты экземпляра (собственные):
        country (str) страна-производитель
        germination_period (str) срок прорастания
        color (str) цвет
    """

    country: str
    germination_period: str
    color: str

    def __init__(
        self,
        name: str,
        description: str,
        price: float,
        quantity: int,
        country: str,
        germination_period: str,
        color: str,
    ) -> None:
        super().__init__(
            name, description, price, quantity
        )  # общие атрибуты задаёт родитель
        self.country = country
        self.germination_period = germination_period
        self.color = color


# ниже проверочный код

if __name__ == "__main__":
    product1 = Product(
        "Samsung Galaxy S23 Ultra", "256GB, Серый цвет, 200MP камера", 180000.0, 5
    )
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

    category1 = Category(
        "Смартфоны",
        "Смартфоны, как средство не только коммуникации, но и получения дополнительных функций для удобства жизни",
        [product1, product2, product3],
    )

    print(category1.name == "Смартфоны")
    print(category1.description)
    print(len(category1.products))
    print(category1.category_count)
    print(category1.product_count)

    product4 = Product('55" QLED 4K', "Фоновая подсветка", 123000.0, 7)
    category2 = Category(
        "Телевизоры",
        "Современный телевизор, который позволяет наслаждаться просмотром, станет вашим другом и помощником",
        [product4],
    )

    print(category2.name)
    print(category2.description)
    print(len(category2.products))
    print(category2.products)

    print(Category.category_count)
    print(Category.product_count)
