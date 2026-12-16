"""
Тесты для новой функциональности модуля main_17_1

Проверяется новая функциональность ДЗ 17.1 :
    1. Product.__init__ и сеттер Product.quantity - попытка задать недопустимое
       количество:
           quantity == 0  -> ZeroQuantityError (наследник ValueError) с сообщением
                             "Товар с нулевым количеством не может быть добавлен"
           quantity < 0   -> ValueError ("Количество товара не может быть
                             отрицательным")
           не целое число -> TypeError
    2. Category.middle_price() - средняя цена товаров категории и случай
       пустой категории (деление на ноль обработан, возвращается 0)
    3. ZeroQuantityError - собственный класс исключения при добавлении товара
       с нулевым количеством в Category.add_product и в Order.__init__

Перед каждым тестом счётчики классов Category обнуляются фикстурой,
чтобы результаты не зависели от порядка запуска тестов.

"""

import pytest

from src.main_17_1 import (
    Category,
    LawnGrass,
    Order,
    Product,
    Smartphone,
    ZeroQuantityError,
)

MESSAGE = "Товар с нулевым количеством не может быть добавлен"


@pytest.fixture(autouse=True)
def reset_category_counters():
    """Обнуляет счётчики класса Category перед каждым тестом"""
    Category.category_count = 0
    Category.product_count = 0


def make_product(name="Товар 1", price=100.0, quantity=5):
    """обычный товар с заведомо ненулевым количеством"""
    return Product(name, "Описание товара", price, quantity)


def make_smartphone(name="Смартфон 1", price=180000.0, quantity=5):
    """смартфон"""
    return Smartphone(
        name, "256GB, Серый цвет", price, quantity, 95.5, "S23", 256, "Серый"
    )


def make_grass(name="Газонная трава", price=500.0, quantity=10):
    """газонная трава"""
    return LawnGrass(
        name, "Элитная трава", price, quantity, "Россия", "7 дней", "Зеленый"
    )


def force_quantity(product, value):
    """Меняет количество товара напрямую в приватном атрибуте, минуя сеттер
    quantity (сам сеттер ноль и минус уже не пропускают) - так проверяются
    страховочные проверки Category.add_product и Order.__init__
    """
    product._Product__quantity = value
    return product


def test_product_zero_quantity_raises_value_error():
    """Product с quantity=0: ожидается ValueError с текстом из условия задания"""
    with pytest.raises(ValueError) as error:
        Product("Пустой товар", "Количество равно нулю", 100.0, 0)

    assert str(error.value) == MESSAGE


def test_product_zero_quantity_raises_custom_error():
    """то же исключение ловится собственным классом ZeroQuantityError"""
    with pytest.raises(ZeroQuantityError):
        Product("Пустой товар", "Количество равно нулю", 100.0, 0)


def test_zero_quantity_error_is_value_error():
    """собственный класс исключения наследуется от ValueError"""
    assert issubclass(ZeroQuantityError, ValueError)


@pytest.mark.parametrize("quantity", [0, -1])
def test_product_not_created_for_bad_quantity(quantity):
    """исключение в __init__ до присваивания атрибутов: объект не создаётся.
    нулевое количество - ZeroQuantityError, отрицательное - ValueError
    """
    expected = ZeroQuantityError if quantity == 0 else ValueError
    with pytest.raises(expected):
        Product("Пустой товар", "Количество не положительное", 100.0, quantity)


def test_product_negative_quantity_raises_value_error():
    """Product с отрицательным количеством: ValueError со своим сообщением"""
    with pytest.raises(ValueError) as error:
        Product("Отрицательный товар", "Количество меньше нуля", 100.0, -5)

    assert "отрицательн" in str(error.value).lower()


def test_product_negative_quantity_is_not_zero_quantity_error():
    """отрицательное количество - это ValueError, а не ZeroQuantityError"""
    with pytest.raises(ValueError) as error:
        Product("Отрицательный товар", "Количество меньше нуля", 100.0, -5)

    assert not isinstance(error.value, ZeroQuantityError)


@pytest.mark.parametrize("quantity", ["5", 5.0, None, True])
def test_product_not_a_number_quantity_raises_type_error(quantity):
    """количество должно быть целым числом: строка, дробное и bool - TypeError"""
    with pytest.raises(TypeError):
        Product("Некорректное количество", "Описание", 100.0, quantity)


def test_quantity_setter_rejects_zero():
    """нулевым количество сделать нельзя и через сеттер свойства quantity"""
    product = make_product(quantity=5)

    with pytest.raises(ZeroQuantityError) as error:
        product.quantity = 0

    assert str(error.value) == MESSAGE
    assert product.quantity == 5


def test_quantity_setter_rejects_negative():
    """отрицательным количество сделать нельзя и через сеттер свойства quantity"""
    product = make_product(quantity=5)

    with pytest.raises(ValueError):
        product.quantity = -10

    assert product.quantity == 5


def test_quantity_increases_by_property():
    """product.quantity += ... работает: старое значение читается, новое проходит проверку"""
    product = make_product(quantity=5)
    product.quantity += 3

    assert product.quantity == 8


@pytest.mark.parametrize("quantity", [0, -2])
@pytest.mark.parametrize(
    "factory",
    [
        lambda quantity: Product("Обычный товар", "Описание", 100.0, quantity),
        lambda quantity: Smartphone(
            "Смартфон", "Описание", 100.0, quantity, 90.0, "X", 64, "Белый"
        ),
        lambda quantity: LawnGrass(
            "Трава", "Описание", 100.0, quantity, "Россия", "5 дней", "Зеленый"
        ),
    ],
    ids=["Product", "Smartphone", "LawnGrass"],
)
def test_heirs_reject_not_positive_quantity(factory, quantity):
    """наследники не создаются ни с нулевым, ни с отрицательным количеством:
    проверка получена по наследству от Product
    """
    with pytest.raises(ValueError):
        factory(quantity)


@pytest.mark.parametrize(
    "factory",
    [
        lambda: Product("Обычный товар", "Описание", 100.0, 1),
        lambda: Smartphone("Смартфон", "Описание", 100.0, 1, 90.0, "X", 64, "Белый"),
        lambda: LawnGrass("Трава", "Описание", 100.0, 1, "Россия", "5 дней", "Зеленый"),
    ],
    ids=["Product", "Smartphone", "LawnGrass"],
)
def test_positive_quantity_is_created(factory):
    """положительное количество создаёт объект без исключения - проверка и для наследников"""
    product = factory()
    assert product.quantity == 1


def test_middle_price_of_category():
    """средняя цена: сумма цен делится на количество товаров категории"""
    category = Category(
        "Смартфоны",
        "Техника",
        [make_product("Товар 1", 100.0, 5), make_product("Товар 2", 200.0, 3)],
    )

    assert category.middle_price() == 150.0


def test_middle_price_ignores_quantity():
    """по условию деление идёт на число товаров, а не на число штук:
    два разных товара в разном количестве дают то же среднее значение цены,
    что и по одной штуке каждого товара
    """
    category = Category(
        "Разное",
        "Товары в разном количестве",
        [make_product("Товар 1", 100.0, 100), make_product("Товар 2", 300.0, 1)],
    )

    assert category.middle_price() == 200.0


def test_middle_price_single_product():
    """один товар - средняя цена равна его цене"""
    category = Category(
        "Один товар",
        "Категория из одного товара",
        [make_product("Товар 1", 1234.56, 2)],
    )

    assert category.middle_price() == 1234.56


def test_middle_price_empty_category_returns_zero():
    """пустая категория: деление на ноль обработано, возвращается 0"""
    category = Category("Пустая", "Товаров нет", [])

    assert category.middle_price() == 0


def test_middle_price_after_add_product():
    """средняя цена пересчитывается после добавления товара в категорию"""
    category = Category("Товары", "Категория", [make_product("Товар 1", 100.0, 5)])
    category.add_product(make_product("Товар 2", 400.0, 1))

    assert category.middle_price() == 250.0


def test_middle_price_of_category_with_heirs():
    """смешанная категория из Product и его наследников: считаются только price"""
    category = Category(
        "Смешанная",
        "Товары разных классов",
        [make_smartphone(price=100.0), make_grass(price=200.0)],
    )

    assert category.middle_price() == 150.0


def test_add_product_with_zero_quantity_raises_custom_error():
    """добавление товара с нулевым остатком: ZeroQuantityError с сообщением.
    количество ставим напрямую в приватном атрибуте, потому что сеттер quantity
    нулём его уже не делает
    """
    category = Category("Категория", "Описание", [])
    product = force_quantity(make_grass(quantity=1), 0)

    with pytest.raises(ZeroQuantityError) as error:
        category.add_product(product)

    assert MESSAGE in str(error.value)


def test_add_product_with_zero_quantity_not_added():
    """товар с нулевым количеством не попадает в список и не меняет счётчики"""
    category = Category("Категория", "Описание", [])
    product = force_quantity(make_product("Пустой на складе", 100.0, 1), 0)

    with pytest.raises(ZeroQuantityError):
        category.add_product(product)

    assert category.products == ""
    assert Category.product_count == 0


def test_add_product_success_increments_counter():
    """успешное добавление: товар в списке, счётчик товаров увеличен"""
    category = Category("Категория", "Описание", [])
    category.add_product(make_product("Товар 1", 100.0, 5))

    assert Category.product_count == 1
    assert "Товар 1" in category.products


def test_add_product_not_a_product_raises_type_error():
    """в категорию нельзя добавлять не товар"""
    category = Category("Категория", "Описание", [])

    with pytest.raises(TypeError):
        category.add_product("Not a product")


def test_category_init_rejects_zero_quantity_product():
    """товар с нулевым количеством нельзя создать и передать в категорию:
    проверка из Product.__init__ срабатывает раньше
    """
    with pytest.raises(ValueError) as error:
        Category("Категория", "Описание", [Product("Пустой товар", "0 шт.", 100.0, 0)])

    assert str(error.value) == MESSAGE
    assert Category.product_count == 0


def test_category_init_rejects_negative_quantity_product():
    """товар с отрицательным количеством в категорию не попадает, создаётся ValueError"""
    with pytest.raises(ValueError) as error:
        Category("Категория", "Описание", [Product("Минус", "-5 шт.", 100.0, -5)])

    assert "отрицательн" in str(error.value).lower()
    assert Category.product_count == 0


def test_category_rejects_zero_quantity_product_changed_directly():
    """страховочная проверка add_product: товар, у которого количество обнулили
    напрямую минуя сеттер quantity в категорию не добавляется
    """
    category = Category("Категория", "Описание", [])
    product = force_quantity(make_product("Опустел", 100.0, 4), 0)

    with pytest.raises(ZeroQuantityError):
        category.add_product(product)

    assert category.products == ""
    assert Category.product_count == 0


def test_order_with_zero_quantity_product_raises_custom_error():
    """заказ товара с нулевым остатком: ZeroQuantityError с сообщением"""
    product = force_quantity(make_grass(quantity=1), 0)

    with pytest.raises(ZeroQuantityError) as error:
        Order("Заказ", "Покупка", product, 2)

    assert MESSAGE in str(error.value)


@pytest.mark.parametrize("product_count", [0, -3])
def test_order_not_positive_product_count_raises_type_error(product_count):
    """заказ с нулевым или отрицательным количеством товара в заказе - TypeError"""
    with pytest.raises(TypeError):
        Order("Заказ", "Покупка", make_product(), product_count)


def test_order_success_total_cost():
    """успешный заказ"""
    order = Order("Заказ", "Покупка", make_product(price=100.0, quantity=5), 3)

    assert order.product_count == 3
    assert order.total_cost == 300.0
