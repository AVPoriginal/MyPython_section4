"""
Тесты для классов Product и Category модуля module_14_1.py
"""

import pytest

from src.main_14_1 import Category, Product

# фикстуры для теста


@pytest.fixture(autouse=True)
def reset_counters():
    """Обнуляет счётчики класса перед каждым тестом
    чтобы тесты не зависели друг от друга"""
    Category.category_count = 0
    Category.product_count = 0
    yield


@pytest.fixture
def products():
    """Три товара для категории"""
    return [
        Product(
            "Samsung Galaxy S23 Ultra", "256GB, Серый цвет, 200MP камера", 180000.0, 5
        ),
        Product("Iphone 15", "512GB, Gray space", 210000.0, 8),
        Product("Xiaomi Redmi Note 11", "1024GB, Синий", 31000.0, 14),
    ]


@pytest.fixture
def product():
    """Один товар с ценой с копейками"""
    return Product('55" QLED 4K', "Фоновая подсветка", 123000.99, 7)


@pytest.fixture
def category(products):
    """Категория «Смартфоны» с тремя товарами"""
    return Category(
        "Смартфоны",
        "Смартфоны, как средство не только коммуникации, "
        "но и получения дополнительных функций для удобства жизни",
        products,
    )


# инициализация Product


def test_product_initialization_attributes(products):
    """Атрибуты товара сохраняются в том порядке в котором переданы"""
    product1 = products[0]
    assert product1.name == "Samsung Galaxy S23 Ultra"
    assert product1.description == "256GB, Серый цвет, 200MP камера"
    assert product1.price == 180000.0
    assert product1.quantity == 5


def test_product_price_is_float_with_kopecks(product):
    """Цена хранится как float и допускает копейки"""
    assert isinstance(product.price, float)
    assert product.price == 123000.99


@pytest.mark.parametrize(
    "raw_price, expected", [(100, 100.0), ("250.50", 250.5), (99.99, 99.99)]
)
def test_product_price_converted_to_float(raw_price, expected):
    """Любое переданное число приводится к float."""
    assert Product("Товар", "Описание", raw_price, 1).price == expected


def test_product_quantity_is_int_in_pieces(products):
    """Количество — целое число штук"""
    for item in products:
        assert isinstance(item.quantity, int)
        assert item.quantity > 0


def test_product_quantity_float_becomes_int():
    """Дробное количество приводится к целому числу штук"""
    item = Product("Мышь", "Беспроводная", 1999.5, 3.9)
    assert isinstance(item.quantity, int)
    assert item.quantity == 3


def test_product_str_contains_price_and_quantity(product):
    """Текстовое представление содержит цену с двумя знаками и остаток в штуках"""
    text = str(product)
    assert "123000.99 руб." in text
    assert "Остаток: 7 шт." in text


# инициализация Category


def test_category_initialization_attributes(category, products):
    """Атрибуты категории сохраняются, список товаров остаётся списком Product"""
    assert category.name == "Смартфоны"
    assert category.description.startswith("Смартфоны, как средство")
    assert category.products == products
    assert len(category.products) == 3
    assert all(isinstance(item, Product) for item in category.products)


def test_category_products_list_only_product_objects(category):
    """В атрибуте products лежат именно объекты класса Product"""
    assert isinstance(category.products, list)
    assert all(type(item) is Product for item in category.products)


def test_category_rejects_non_list_products():
    """Если products не список — TypeError"""
    with pytest.raises(TypeError):
        Category("Телевизоры", "Описание", Product("TV", "4K", 123000.0, 1))


def test_category_rejects_non_product_items(products):
    """Если внутри списка не объект Product — TypeError и категория не создаётся"""
    with pytest.raises(TypeError):
        Category("Планшеты", "Описание", [products[0], "Iphone 15"])
    assert Category.category_count == 0


def test_category_empty_products_allowed():
    """Пустая категория допустима - товаров 0 - категория посчитана"""
    empty = Category("Пустая", "Категория без товаров", [])
    assert empty.products == []
    assert Category.product_count == 0
    assert Category.category_count == 1


def test_category_counters_available_from_instance(category):
    """Счётчики доступны и через экземпляр, и через класс, и значения совпадают"""
    assert category.category_count == Category.category_count == 1
    assert category.product_count == Category.product_count == 3


#  проверка счётчиков


def test_product_count_after_one_category(category):
    """product_count равен количеству товаров в категории"""
    assert Category.product_count == 3


def test_category_count_increases(category, product):
    """category_count увеличивается на 1 при создании каждой категории"""
    assert Category.category_count == 1
    Category("Телевизоры", "Современный телевизор", [product])
    assert Category.category_count == 2


def test_product_count_accumulates_across_categories(category, product):
    """product_count суммирует товары всех категорий"""
    Category("Телевизоры", "Современный телевизор", [product])
    assert Category.product_count == 4


def test_counters_independent_of_quantity_value(category, products):
    """Считаются сами товары (позиции) а не сумма их остатков в штуках"""
    assert Category.product_count == len(products) == 3
    assert Category.product_count != sum(item.quantity for item in products)


def test_counters_are_class_level(products):
    """Счётчики принадлежат классу и видны у всех экземпляров одновременно"""
    first = Category("Категория 1", "Описание 1", products[:1])
    second = Category("Категория 2", "Описание 2", products[1:])
    assert first.category_count == second.category_count == 2
    assert first.product_count == second.product_count == 3
