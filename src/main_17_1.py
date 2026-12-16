"""
Модуль ДЗ 17.1

Классы:
    ZeroQuantityError   - собственный класс исключения
    BaseProduct (ABC)   - абстрактный базовый класс товаров: общие атрибуты
        (name, description, price, quantity), абстрактные свойство price,
        __str__, __add__ и фабричный метод new_product
    InfoMixin           - класс-миксин: печатает в консоль сообщение о создании
        объекта (класс и параметры) через __repr__ и вызывает super().__new__
    Product(InfoMixin, BaseProduct) - основной класс товара
    Smartphone, LawnGrass - наследники Product
    BaseEntity (ABC)    - абстрактный общий предок для Category и Order
    Category, Order     - наследники BaseEntity; Category считает среднюю цену
        своих товаров, Order хранит один товар, его количество и итоговую стоимость
    ProductIterator     - вспомогательный класс для перебора товаров категории

Импортов модулей ДЗ 15.1, 16.1, 16.2  нет. Весь код собран в одном файле,
При выполнении файла выполняется проверочный код.
"""

from abc import ABC, abstractmethod
from typing import List


class ZeroQuantityError(ValueError):
    """Собственный класс исключения для событий, когда в Category или Order
     пытаются добавить товар, у которого нулевое количество на складе.
    Наследуется от ValueError, ловит и попытку создать товар с нулевым количеством
     в Product.__init__.
    """

    pass


class BaseProduct(ABC):
    """Абстрактный базовый класс товара: общая функциональность всех продуктов.
    Атрибуты экземпляра (общие для любого товара):
        name (str): название товара
        description (str): описание товара
        quantity (int): количество товара в наличии (в наследниках - всегда положительное)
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
    <main_17_1.Product object at 0x...>).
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
        __quantity (int): приватный атрибут количества товара в наличии;
            доступен через свойство quantity и всегда больше нуля
        __price (float): приватный атрибут цены
    Свойства:
        quantity (int): количество товара в наличии (геттер + сеттер с проверками)
        price (float): цена товара (геттер + сеттер с проверками)
    """

    name: str
    description: str
    quantity: int

    def __init__(
        self, name: str, description: str, price: float, quantity: int
    ) -> None:
        # Пункт 1 (и доработка про отрицательное количество): товар с
        # некорректным количеством создаваться не должен.
        # Проверка стоит до присваивания атрибутов, поэтому объект с нулевым,
        # отрицательным или не целым количеством не создаётся вовсе. raise
        # передаёт сообщение в исключение.
        # Если исключение не обработать, выполнение программы прерывается.
        if not isinstance(quantity, int) or isinstance(quantity, bool):
            raise TypeError("Количество товара должно быть целым числом")

        if quantity < 0:
            raise ValueError(
                "Количество товара не может быть отрицательным"
            )  # отрицательное количество запрещено

        if quantity == 0:
            raise ZeroQuantityError(
                "Товар с нулевым количеством не может быть добавлен"
            )

        self.name = name
        self.description = description
        self.__price = price  # приватный атрибут цены
        self.__quantity = quantity  # приватный атрибут количества

    @classmethod
    def new_product(
        cls, product_data: dict, products: List["Product"] = None
    ) -> "Product":
        """Создаёт объект Product из словаря с данными товара.
        Если в списке products уже есть товар с таким же названием,
        количество складывается, а цена выбирается наибольшая.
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
    def quantity(self) -> int:
        """Геттер приватного атрибута количества"""
        return self.__quantity

    @quantity.setter
    def quantity(self, new_quantity: int) -> None:
        """Сеттер количества: значение снова проходит проверку, поэтому нулём или
        отрицательным числом количество сделать нельзя
        """
        if not isinstance(new_quantity, int) or isinstance(new_quantity, bool):
            raise TypeError("Количество товара должно быть целым числом")

        if new_quantity < 0:
            raise ValueError("Количество товара не может быть отрицательным")

        if new_quantity == 0:
            raise ZeroQuantityError(
                "Товар с нулевым количеством не может быть добавлен"
            )

        self.__quantity = new_quantity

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

    def __add__(self, other) -> float:
        """Складывает два товара одного класса: суммарная стоимость всех товаров
        на складе у обоих объектов (цена * количество).
        Smartphone и LawnGrass между собой и с базовым Product не складываются
        """
        if type(self) is not type(other):
            raise TypeError(
                f"Складывать можно только объекты одного класса товаров, "
                f"а складываются {type(self).__name__} и {type(other).__name__}: {other!r}"
            )

        return self.price * self.quantity + other.price * other.quantity


class Smartphone(Product):
    """Класс смартфон - наследник Product
    Атрибуты экземпляра (унаследованы от Product):
        name (str) название товара
        description (str) описание товара
        quantity (int) количество товара в наличии (не может быть нулевым
                       или отрицательным - проверка наследника не меняет)
        __price (float) приватный атрибут цены
    Атрибуты экземпляра (собственные):
        efficiency (float) производительность
        model (str) модель
        memory (int) объём встроенной памяти
        color (str) цвет
    Проверка ненулевого и неотрицательного количества наследуется из Product
    (__init__ и сеттер свойства quantity)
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
        )  # общие атрибуты задаёт родитель, он же проверяет количество
        self.efficiency = efficiency
        self.model = model
        self.memory = memory
        self.color = color


class LawnGrass(Product):
    """Класс трава газонная - наследник Product
    Атрибуты экземпляра (унаследованы от Product):
        name (str) название товара
        description (str) описание товара
        quantity (int) количество товара в наличии (не может быть нулевым
                       или отрицательным - проверка наследника не меняет)
        __price (float) приватный атрибут цены
    Атрибуты экземпляра (собственные):
        country (str) страна-производитель
        germination_period (str) срок прорастания
        color (str) цвет
    Проверка ненулевого и неотрицательного количества наследуется из Product
    (__init__ и сеттер свойства quantity)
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
        )  # общие атрибуты задаёт родитель, он же проверяет количество
        self.country = country
        self.germination_period = germination_period
        self.color = color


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
                    f"В списке товаров категории должен быть объект Product "
                    f"или его наследник, а получен объект {type(product).__name__}: {product!r}"
                )

        self.name = name
        self.description = description
        self.__products = products  # приватный список товаров
        Category.category_count += 1
        Category.product_count += len(products)

    def add_product(self, product: Product) -> None:
        """Добавляет товар в приватный список товаров категории.
         - подходят объект Product и его наследники, любой другой объект добавлять нельзя.
         - товар с нулевым количеством в категорию не добавляется
         - товар нулевого количества уже не создаётся (проверка в Product.__init__
        и в сеттере quantity), эта проверка если приватное значение количества поменяли
        напрямую (product._Product__quantity = 0)
        """
        if not isinstance(product, Product):
            raise TypeError(
                f"В список товаров категории можно добавить объект Product "
                f"или его наследника, а получен объект {type(product).__name__}: {product!r}"
            )

        if product.quantity == 0:
            raise ZeroQuantityError(
                f"Товар с нулевым количеством не может быть добавлен: {product.name}"
            )

        self.__products.append(product)
        Category.product_count += 1

    def middle_price(self) -> float:
        """Средняя цена всех товаров категории: сумма цен (product.price)
        делится на количество товаров в категории.
        пустая категория - это деление на ноль, поэтому возвращается 0,
        чтобы код не останавливался по условию задания
        """
        try:
            total_price = sum(product.price for product in self.__products)
            return total_price / len(self.__products)
        except ZeroDivisionError:
            # товаров в категории нет, средняя цена не определяется - возвращаем 0
            return 0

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
        """Количество в заказе не может быть ни нулевым, ни отрицательным -
        проверка product_count <= 0; само число должно быть целым (TypeError).
        Страховка product.quantity == 0 нужна на случай, когда количество товара
        изменили напрямую, минуя сеттер quantity
        """
        if not isinstance(product, Product):
            raise TypeError(
                f"В заказе может быть указан объект Product или его наследник, "
                f"а получен объект {type(product).__name__}: {product!r}"
            )
        if not isinstance(product_count, int) or product_count <= 0:
            raise TypeError(
                "Количество товара в заказе должно быть положительным целым числом"
            )

        if product.quantity == 0:
            raise ZeroQuantityError(
                f"Товар с нулевым количеством не может быть добавлен в заказ: {product.name}"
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


if __name__ == "__main__":
    try:
        product_invalid = Product("Бракованный товар", "Неверное количество", 1000.0, 0)
    except ValueError as e:
        print(
            "Возникла ошибка ValueError прерывающая работу программы при попытке добавить продукт с нулевым количеством"
        )
    else:
        print(
            "Не возникла ошибка ValueError при попытке добавить продукт с нулевым количеством"
        )

    product1 = Product(
        "Samsung Galaxy S23 Ultra", "256GB, Серый цвет, 200MP камера", 180000.0, 5
    )
    product2 = Product("Iphone 15", "512GB, Gray space", 210000.0, 8)
    product3 = Product("Xiaomi Redmi Note 11", "1024GB, Синий", 31000.0, 14)

    category1 = Category(
        "Смартфоны", "Категория смартфонов", [product1, product2, product3]
    )

    print(category1.middle_price())

    category_empty = Category("Пустая категория", "Категория без продуктов", [])
    print(category_empty.middle_price())
