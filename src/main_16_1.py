"""
Модуль ДЗ 16.1
Определены два класса наследника класса Product из ДЗ 15.1:
Smartphone
LawnGrass
Общие атрибуты (name, description, price, quantity) и методы (price, __str__,
__add__, new_product) остаются в классе родителе, наследники описывают только свои поля
Файл main_15_1.py не изменён, доработка Product.__add__ и Category.add_product
выполнена здесь заменой только двух методов, без копирования кода всего класса
Product.__add__ складывает только объекты одного класса (проверка через type()),
Category.add_product принимает только Product и его наследников (проверка isinstance)
При выполнении файла выполняется заданный проверочный код
"""

from src.main_15_1 import Category, Product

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


if __name__ == "__main__":
    smartphone1 = Smartphone(
        "Samsung Galaxy S23 Ultra",
        "256GB, Серый цвет, 200MP камера",
        180000.0,
        5,
        95.5,
        "S23 Ultra",
        256,
        "Серый",
    )
    smartphone2 = Smartphone(
        "Iphone 15", "512GB, Gray space", 210000.0, 8, 98.2, "15", 512, "Gray space"
    )
    smartphone3 = Smartphone(
        "Xiaomi Redmi Note 11",
        "1024GB, Синий",
        31000.0,
        14,
        90.3,
        "Note 11",
        1024,
        "Синий",
    )

    print(smartphone1.name)
    print(smartphone1.description)
    print(smartphone1.price)
    print(smartphone1.quantity)
    print(smartphone1.efficiency)
    print(smartphone1.model)
    print(smartphone1.memory)
    print(smartphone1.color)

    print(smartphone2.name)
    print(smartphone2.description)
    print(smartphone2.price)
    print(smartphone2.quantity)
    print(smartphone2.efficiency)
    print(smartphone2.model)
    print(smartphone2.memory)
    print(smartphone2.color)

    print(smartphone3.name)
    print(smartphone3.description)
    print(smartphone3.price)
    print(smartphone3.quantity)
    print(smartphone3.efficiency)
    print(smartphone3.model)
    print(smartphone3.memory)
    print(smartphone3.color)

    grass1 = LawnGrass(
        "Газонная трава",
        "Элитная трава для газона",
        500.0,
        20,
        "Россия",
        "7 дней",
        "Зеленый",
    )
    grass2 = LawnGrass(
        "Газонная трава 2",
        "Выносливая трава",
        450.0,
        15,
        "США",
        "5 дней",
        "Темно-зеленый",
    )

    print(grass1.name)
    print(grass1.description)
    print(grass1.price)
    print(grass1.quantity)
    print(grass1.country)
    print(grass1.germination_period)
    print(grass1.color)

    print(grass2.name)
    print(grass2.description)
    print(grass2.price)
    print(grass2.quantity)
    print(grass2.country)
    print(grass2.germination_period)
    print(grass2.color)

    smartphone_sum = smartphone1 + smartphone2
    print(smartphone_sum)

    grass_sum = grass1 + grass2
    print(grass_sum)

    try:
        invalid_sum = smartphone1 + grass1
    except TypeError:
        print("Возникла ошибка TypeError при попытке сложения")
    else:
        print("Не возникла ошибка TypeError при попытке сложения")

    category_smartphones = Category(
        "Смартфоны", "Высокотехнологичные смартфоны", [smartphone1, smartphone2]
    )
    category_grass = Category(
        "Газонная трава", "Различные виды газонной травы", [grass1, grass2]
    )

    category_smartphones.add_product(smartphone3)

    print(category_smartphones.products)

    print(Category.product_count)

    try:
        category_smartphones.add_product("Not a product")
    except TypeError:
        print("Возникла ошибка TypeError при добавлении не продукта")
    else:
        print("Не возникла ошибка TypeError при добавлении не продукта")
