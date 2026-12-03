"""Тесты для классов Product и Category из main_14_2.py

Запуск:
    pytest --cov=src --cov-report=term-missing --cov-report=html
"""

import pytest

from src.main_14_2 import Category, Product

PRICE_ERROR = "Цена не должна быть нулевая или отрицательная"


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
    """Категория из двух товаров"""
    p1 = make_product(name="Samsung Galaxy S23 Ultra", price=180000.0, quantity=5)
    p2 = make_product(name="Iphone 15", price=210000.0, quantity=8)
    return Category("Смартфоны", "Описание категории", [p1, p2])


@pytest.fixture
def ask(monkeypatch):
    """Подмена input(): возвращает переданный ответ либо выбрасывает исключение"""

    def _ask(answer=None, side_effect=None):
        if side_effect is not None:

            def _raise(*args):
                raise side_effect

            monkeypatch.setattr("builtins.input", _raise)

        else:
            monkeypatch.setattr("builtins.input", lambda *args: answer)

    return _ask


@pytest.fixture
def no_input(monkeypatch):
    """input() не должен вызываться; если вызван — тест падает"""

    def _boom(*args):
        raise AssertionError("input() не должен вызываться")

    monkeypatch.setattr("builtins.input", _boom)


#  тест Product.__init__


def test_attributes_set_from_arguments(make_product):
    p = make_product(
        name="Samsung Galaxy S23 Ultra", description="256GB", price=180000.0, quantity=5
    )
    assert p.name == "Samsung Galaxy S23 Ultra"
    assert p.description == "256GB"
    assert p.price == 180000.0
    assert p.quantity == 5


def test_price_is_private(make_product):
    """У экземпляра нет публичного атрибута __price, только name mangling"""
    p = make_product()
    with pytest.raises(AttributeError):
        p.__price
    assert p._Product__price == 180000.0


# тест геттер и сеттер цены Product


def test_getter_returns_private_price(product):
    assert product.price == 180000.0


def test_setter_increases_price_without_confirmation(product, no_input):
    """Повышение цены не требует подтверждения через input"""
    product.price = 200000.0
    assert product.price == 200000.0


@pytest.mark.parametrize("bad_price", [0, 0.0, -100, -0.01])
def test_setter_rejects_not_positive_price(product, capsys, bad_price):
    product.price = bad_price
    assert product.price == 180000.0
    assert PRICE_ERROR in capsys.readouterr().out


def test_setter_returns_no_value(product, capsys, no_input):
    """Сеттер не возвращает никакого значения"""
    assert Product.price.fset(product, 0) is None
    assert PRICE_ERROR in capsys.readouterr().out
    # повышение цены не запрашивает подтверждения, поэтому input() не нужен
    assert Product.price.fset(product, 200000.0) is None
    assert product.price == 200000.0


@pytest.mark.parametrize("answer", ["y", "Y", " y ", "y\n"])
def test_setter_decrease_confirmed(product, ask, answer):
    ask(answer)
    product.price = 800
    assert product.price == 800


@pytest.mark.parametrize("answer", ["n", "", "no", "да", "yes", "Y and N", "  yes  "])
def test_setter_decrease_declined(product, ask, answer):
    ask(answer)
    product.price = 800
    assert product.price == 180000.0


def test_setter_decrease_without_input_declines(product, ask):
    """Если ввод недоступен (EOF), цена не понижается и ошибка не возникает"""
    ask(side_effect=EOFError)
    product.price = 800
    assert product.price == 180000.0


def test_setter_equal_price_no_prompt(product, no_input):
    """Равная цена не считается понижением: подтверждения не запрашивается"""
    product.price = 180000.0
    assert product.price == 180000.0


# тест Product.new_product


def test_new_product_creates_object_from_dict():
    data = {
        "name": "Iphone 15",
        "description": "512GB, Gray space",
        "price": 210000.0,
        "quantity": 8,
    }
    p = Product.new_product(data)
    assert isinstance(p, Product)
    assert p.name == "Iphone 15"
    assert p.description == "512GB, Gray space"
    assert p.price == 210000.0
    assert p.quantity == 8


def test_new_product_duplicate_sums_quantities(make_product):
    old = make_product(name="Iphone 15", price=1000.0, quantity=5)
    data = {"name": "Iphone 15", "description": "512GB", "price": 1000.0, "quantity": 3}
    result = Product.new_product(data, [old])
    assert result is old, "должен вернуться существующий товар"
    assert result.quantity == 8


@pytest.mark.parametrize(
    "old_price, new_price, expected",
    [
        (1000.0, 1500.0, 1500.0),  # новая цена выше — берём новую
        (1500.0, 900.0, 1500.0),  # новая цена ниже — оставляем старую
        (1000.0, 1000.0, 1000.0),  # цены равны
    ],
)
def test_new_product_keeps_higher_price(make_product, old_price, new_price, expected):
    old = make_product(name="Iphone 15", price=old_price, quantity=5)
    data = {
        "name": "Iphone 15",
        "description": "512GB",
        "price": new_price,
        "quantity": 3,
    }
    result = Product.new_product(data, [old])
    assert result.price == expected
    assert result.quantity == 8


def test_new_product_different_name_creates_new(make_product, no_input):
    old = make_product(name="Iphone 15", price=1000.0, quantity=5)
    data = {
        "name": "Xiaomi Redmi Note 11",
        "description": "1024GB",
        "price": 31000.0,
        "quantity": 14,
    }
    result = Product.new_product(data, [old])
    assert result is not old
    assert result.name == "Xiaomi Redmi Note 11"
    assert result.quantity == 14
    assert old.quantity == 5


@pytest.mark.parametrize("products", [None, []])
def test_new_product_without_list_creates_new(make_product, products):
    data = {
        "name": "TV QLED 4K",
        "description": "Фоновая подсветка",
        "price": 123000.0,
        "quantity": 7,
    }
    result = Product.new_product(data, products)
    assert result.name == "TV QLED 4K"
    assert result.price == 123000.0


# тест Category


def test_category_attributes_set_from_arguments(make_product):
    p1 = make_product(name="Iphone 15")
    category = Category("Смартфоны", "Описание категории", [p1])
    assert category.name == "Смартфоны"
    assert category.description == "Описание категории"
    assert category._Category__products == [p1]


def test_products_list_is_private(category):
    """Прямого доступа к списку товаров извне нет"""
    with pytest.raises(AttributeError):
        category.__products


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


def test_products_getter_matches_str_of_each_product(category):
    """Формат геттера категории совпадает со str() каждого товара"""
    lines = category.products.strip("\n").split("\n")
    assert lines == [str(p) for p in category._Category__products]


def test_add_product_appends_and_returns_none(category, make_product):
    result = category.add_product(
        make_product(name='55" QLED 4K', price=123000.0, quantity=7)
    )
    assert result is None
    assert '55" QLED 4K, 123000.00 руб. Остаток: 7 шт.' in category.products
    assert len(category._Category__products) == 3


def test_add_product_increments_product_count(category, make_product):
    """Каждый добавленный товар увеличивает product_count на 1"""
    before = Category.product_count
    category.add_product(make_product(name="TV", price=1.0, quantity=1))
    assert Category.product_count == before + 1
    assert category.product_count == before + 1
    category.add_product(make_product(name="Monitor", price=2.0, quantity=1))
    assert Category.product_count == before + 2


@pytest.mark.parametrize("wrong", ["товар", 10, None, {"name": "TV"}])
def test_add_product_rejects_non_product(category, make_product, wrong):
    """В категорию нельзя добавить объект не являющийся Product"""
    before_count = Category.product_count
    before_size = len(category._Category__products)
    with pytest.raises(TypeError):
        category.add_product(wrong)
    assert Category.product_count == before_count
    assert len(category._Category__products) == before_size


def test_init_counts_categories_and_products(category):
    """Создание категории увеличивает category_count и product_count"""
    assert Category.category_count == 1
    assert Category.product_count == 2
    assert category.category_count == 1
    assert category.product_count == 2


def test_counters_are_shared_between_categories(category, make_product):
    other = Category(
        "ТВ", "Телевизоры", [make_product(name="TV", price=1.0, quantity=1)]
    )
    assert Category.category_count == 2
    assert Category.product_count == 3
    other.add_product(make_product(name="Monitor", price=2.0, quantity=1))
    assert Category.product_count == 4
    assert category.product_count == 4


@pytest.mark.parametrize(
    "bad_products", ["не список", 10, None, {"name": "TV"}, (1, 2)]
)
def test_init_rejects_not_list(bad_products):
    """Конструктор принимает только список"""
    with pytest.raises(TypeError):
        Category("Категория", "Описание", bad_products)
    assert Category.category_count == 0
    assert Category.product_count == 0


def test_init_rejects_non_product_items(make_product):
    """Элементы списка должны быть объектами Product"""
    good = make_product()
    for bad_list in ([{"name": "TV"}], [good, "товар"], [10], [None]):
        with pytest.raises(TypeError):
            Category("Категория", "Описание", bad_list)
    assert Category.category_count == 0
    assert Category.product_count == 0


def test_empty_category_is_allowed():
    """Пустая категория создаётся без ошибок и даёт пустую строку товаров"""
    category = Category("Пустая", "Пустая категория", [])
    assert category.products == ""
    assert Category.category_count == 1
    assert Category.product_count == 0


# тест __str__


def test_str_format(make_product):
    p = make_product(name="Iphone 15", price=210000.0, quantity=8)
    assert str(p) == "Iphone 15, 210000.00 руб. Остаток: 8 шт."
