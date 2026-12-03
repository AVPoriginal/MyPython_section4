"""Тесты для новых возможностей main_15_1.py:
Product.__str__, Product.__add__, Category.__str__,
оптимизированный геттер Category.products и класс-итератор ProductIterator

Запуск:
    pytest --cov=src.main_15_1 --cov-report=term-missing --cov-report=html
"""

import pytest

from src.main_15_1 import Category, Product, ProductIterator

#  фикстуры для тестов


@pytest.fixture(autouse=True)
def reset_counters():
    """Обнуление класс-счётчиков Category перед каждым тестом"""
    Category.category_count = 0
    Category.product_count = 0
    yield


@pytest.fixture
def make_product():
    """Фабрика товаров: вызов с дефолтами"""

    def _make(
        name="Samsung Galaxy S23 Ultra", description="256GB", price=180000.0, quantity=5
    ):
        return Product(name, description, price, quantity)

    return _make


@pytest.fixture
def product(make_product):
    """Стандартный товар с ценой 180000 и количеством 5"""
    return make_product()


@pytest.fixture
def category(make_product):
    """Категория из двух товаров: остаток 5 и 8 шт."""
    p1 = make_product(name="Samsung Galaxy S23 Ultra", price=180000.0, quantity=5)
    p2 = make_product(name="Iphone 15", price=210000.0, quantity=8)
    return Category("Смартфоны", "Описание категории", [p1, p2])


@pytest.fixture
def no_input(monkeypatch):
    """input() не должен вызываться; если вызван — тест падает"""

    def _boom(*args):
        raise AssertionError("input() не должен вызываться")

    monkeypatch.setattr("builtins.input", _boom)


#  тест Product.__str__


def test_str_format(make_product):
    p = make_product(name="Iphone 15", price=210000.0, quantity=8)
    assert str(p) == "Iphone 15, 210000.00 руб. Остаток: 8 шт."


@pytest.mark.parametrize(
    "price, quantity, expected",
    [
        (80.0, 15, "Товар, 80.00 руб. Остаток: 15 шт."),
        (1000.0, 0, "Товар, 1000.00 руб. Остаток: 0 шт."),
        (999999.99, 1, "Товар, 999999.99 руб. Остаток: 1 шт."),
    ],
)
def test_str_format_variants(make_product, price, quantity, expected):
    p = make_product(name="Товар", price=price, quantity=quantity)
    assert str(p) == expected


def test_str_uses_current_price(product, no_input):
    """Строковое представление показывает актуальную цену товара"""
    product.price = 200000.0
    assert str(product) == "Samsung Galaxy S23 Ultra, 200000.00 руб. Остаток: 5 шт."


def test_str_uses_current_quantity(product):
    """Строковое представление показывает актуальный остаток товара"""
    product.quantity = 0
    assert str(product) == "Samsung Galaxy S23 Ultra, 180000.00 руб. Остаток: 0 шт."


#  тест Product.__add__


@pytest.mark.parametrize(
    "price_a, qty_a, price_b, qty_b, expected",
    [
        (100.0, 10, 200.0, 2, 1400.0),  # пример из условия задачи
        (180000.0, 5, 210000.0, 8, 2580000.0),  # Samsung + Iphone
        (180000.0, 5, 31000.0, 14, 1334000.0),  # Samsung + Xiaomi: 900000 + 434000
        (210000.0, 8, 31000.0, 14, 2114000.0),  # Iphone + Xiaomi
        (100.0, 0, 200.0, 0, 0.0),  # товаров нет в наличии
    ],
)
def test_add_returns_total_cost(make_product, price_a, qty_a, price_b, qty_b, expected):
    """Сложение возвращает сумму произведений цены на количество обоих товаров"""
    a = make_product(name="Товар A", price=price_a, quantity=qty_a)
    b = make_product(name="Товар B", price=price_b, quantity=qty_b)
    assert a + b == expected


def test_add_is_symmetric(make_product):
    a = make_product(name="Товар A", price=100.0, quantity=10)
    b = make_product(name="Товар B", price=200.0, quantity=2)
    assert a + b == b + a == 1400.0


def test_add_with_self_doubles_cost(product):
    """Товар можно сложить с самим собой"""
    assert product + product == 180000.0 * 5 * 2


def test_add_returns_number_not_product(make_product):
    """Результат сложения — число, а не объект Product"""
    a = make_product(name="Товар A", price=100.0, quantity=10)
    b = make_product(name="Товар B", price=200.0, quantity=2)
    result = a + b
    assert not isinstance(result, Product)
    assert isinstance(result, (int, float))


@pytest.mark.parametrize("wrong", ["товар", 10, None, 0.0, {"name": "TV"}])
def test_add_rejects_non_product(product, wrong):
    """Складывать можно только объекты Product"""
    with pytest.raises(TypeError):
        product + wrong


def test_add_rejects_category(product, category):
    """Объект Category складывать с товаром нельзя"""
    with pytest.raises(TypeError):
        product + category


def test_add_does_not_change_operands(make_product):
    """Сложение не изменяет цены и количество исходных товаров"""
    a = make_product(name="Товар A", price=100.0, quantity=10)
    b = make_product(name="Товар B", price=200.0, quantity=2)
    assert a + b == 1400.0
    assert (a.price, a.quantity) == (100.0, 10)
    assert (b.price, b.quantity) == (200.0, 2)


#  тест Category.__str__


def test_category_str_sums_quantities(category):
    """Количество продуктов — сумма quantity всех товаров категории"""
    assert str(category) == "Смартфоны, количество продуктов: 13 шт."


def test_category_str_empty_category():
    """Пустая категория даёт нулевое количество продуктов"""
    category = Category("Пустая", "Пустая категория", [])
    assert str(category) == "Пустая, количество продуктов: 0 шт."


def test_category_str_counts_single_product(make_product):
    p = make_product(name="Товар 1", price=80.0, quantity=15)
    category = Category("Категория", "Описание", [p])
    assert str(category) == "Категория, количество продуктов: 15 шт."


@pytest.mark.parametrize("extra_qty, expected", [(7, 20), (0, 13)])
def test_category_str_after_add_product(category, make_product, extra_qty, expected):
    """Добавленный товар увеличивает количество продуктов в строке категории"""
    category.add_product(
        make_product(name='55" QLED 4K', price=123000.0, quantity=extra_qty)
    )
    assert str(category) == f"Смартфоны, количество продуктов: {expected} шт."


def test_category_str_ignores_prices(make_product):
    """На строку категории цены товаров не влияют"""
    cheap = [
        make_product(name="Товар 1", price=1.0, quantity=5),
        make_product(name="Товар 2", price=0.01, quantity=8),
    ]
    category = Category("Смартфоны", "Описание", cheap)
    assert str(category) == "Смартфоны, количество продуктов: 13 шт."


def test_category_str_uses_own_products_only(category, make_product):
    """Каждая категория считает только свои товары"""
    other = Category(
        "ТВ", "Телевизоры", [make_product(name="TV", price=1.0, quantity=100)]
    )
    assert str(category) == "Смартфоны, количество продуктов: 13 шт."
    assert str(other) == "ТВ, количество продуктов: 100 шт."


#  тест оптимизированного геттера Category.products


def test_products_getter_returns_formatted_string(category):
    """Геттер возвращает строку по шаблону "Название, X руб. Остаток: X шт.\n" """
    expected = (
        "Samsung Galaxy S23 Ultra, 180000.00 руб. Остаток: 5 шт.\n"
        "Iphone 15, 210000.00 руб. Остаток: 8 шт.\n"
    )
    assert isinstance(category.products, str)
    assert category.products == expected


@pytest.mark.parametrize(
    "items, expected",
    [
        ([("Товар 1", 80.0, 15)], "Товар 1, 80.00 руб. Остаток: 15 шт.\n"),
        (
            [("Товар 1", 10.0, 1), ("Товар 2", 20, 2)],
            "Товар 1, 10.00 руб. Остаток: 1 шт.\nТовар 2, 20.00 руб. Остаток: 2 шт.\n",
        ),
        ([], ""),
    ],
)
def test_products_getter_format(make_product, items, expected):
    products = [make_product(name=n, price=p, quantity=q) for n, p, q in items]
    category = Category("Категория", "Описание", products)
    assert category.products == expected


def test_products_getter_uses_str_of_product(category):
    """Геттер категории построен на строковом представлении самих товаров"""
    lines = category.products.strip("\n").split("\n")
    assert lines == [str(p) for p in category._Category__products]


#  тест вспомогательного класса-итератора ProductIterator


def test_iterator_yields_all_products_in_order(category):
    """Итератор возвращает все товары категории в порядке их добавления"""
    products = list(ProductIterator(category))
    assert products == category._Category__products
    assert all(isinstance(p, Product) for p in products)


def test_iterator_returns_same_objects(category):
    """Итератор отдаёт сами объекты товаров, а не копии"""
    iterator = ProductIterator(category)
    assert next(iterator) is category._Category__products[0]
    assert next(iterator) is category._Category__products[1]


def test_iterator_raises_stop_iteration_after_last(category):
    """После последнего товара итератор сообщают об окончании перебора"""
    iterator = ProductIterator(category)
    assert next(iterator) is category._Category__products[0]
    assert next(iterator) is category._Category__products[1]
    with pytest.raises(StopIteration):
        next(iterator)


def test_iter_dunder_returns_iterator(category):
    """Объект Category отдаёт ProductIterator"""
    iterator = iter(category)
    assert isinstance(iterator, ProductIterator)
    assert iter(iterator) is iterator


def test_for_loop_over_category(category):
    """Товары категории перебираются обычным циклом for"""
    printed = [str(product) for product in category]
    assert printed == [
        "Samsung Galaxy S23 Ultra, 180000.00 руб. Остаток: 5 шт.",
        "Iphone 15, 210000.00 руб. Остаток: 8 шт.",
    ]


def test_for_loop_over_iterator(category):
    """Экземпляр ProductIterator тоже работает в цикле for"""
    names = []
    for product in ProductIterator(category):
        names.append(product.name)
    assert names == ["Samsung Galaxy S23 Ultra", "Iphone 15"]


def test_iterator_over_empty_category_is_empty():
    """Пустая категория не даёт ни одной итерации"""
    category = Category("Пустая", "Пустая категория", [])
    assert list(ProductIterator(category)) == []
    with pytest.raises(StopIteration):
        next(ProductIterator(category))


def test_iterators_are_independent(category):
    """Каждый итератор считает свой собственный индекс"""
    first = ProductIterator(category)
    second = ProductIterator(category)
    assert next(first) is category._Category__products[0]
    assert next(second) is category._Category__products[0]
    assert next(first) is category._Category__products[1]
    with pytest.raises(StopIteration):
        next(first)
    assert next(second) is category._Category__products[1]


def test_iterator_sees_added_product(category, make_product):
    """Товар добавленный после создания итератора тоже попадёт в перебор"""
    iterator = ProductIterator(category)
    added = make_product(name='55" QLED 4K', price=123000.0, quantity=7)
    category.add_product(added)
    collected = []
    while True:
        try:
            collected.append(next(iterator))
        except StopIteration:
            break
    assert collected[-1] is added


@pytest.mark.parametrize("wrong", ["категория", 10, None, {"name": "Категория"}])
def test_iterator_rejects_non_category(wrong):
    """Итератор принимает только объект Category"""
    with pytest.raises(TypeError):
        ProductIterator(wrong)


def test_iterator_rejects_product(product):
    """Товар вместо категории итератор не примет"""
    with pytest.raises(TypeError):
        ProductIterator(product)
