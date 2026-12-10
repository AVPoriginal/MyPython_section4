"""
Тесты для нового функционала в main_16_1.py:
классов наследников Smartphone и LawnGrass,
сложения только однотипных товаров
и добавления в категорию только Product
и его наследников
доработка методов выполнена в main_16_1 без копирования классов main_15_1

Запуск из корня проекта:
    python -m pytest --cov=src.main_16_1 --cov-report=term-missing --cov-report=html
"""

import pytest

from src.main_15_1 import Category, Product, ProductIterator
from src.main_16_1 import LawnGrass, Smartphone, category_add_product, product_add

#  фикстуры для тестов


@pytest.fixture(autouse=True)
def reset_counters():
    """Обнуление класс-счётчиков Category перед каждым тестом"""
    Category.category_count = 0
    Category.product_count = 0
    yield


@pytest.fixture
def make_smartphone():
    """Фабрика смартфонов: вызов с дефолтами"""

    def _make(
        name="Samsung Galaxy S23 Ultra",
        description="256GB, Серый цвет, 200MP камера",
        price=180000.0,
        quantity=5,
        efficiency=95.5,
        model="S23 Ultra",
        memory=256,
        color="Серый",
    ):
        return Smartphone(
            name, description, price, quantity, efficiency, model, memory, color
        )

    return _make


@pytest.fixture
def make_grass():
    """Фабрика газонной травы: вызов с дефолтами"""

    def _make(
        name="Газонная трава",
        description="Элитная трава для газона",
        price=500.0,
        quantity=20,
        country="Россия",
        germination_period="7 дней",
        color="Зеленый",
    ):
        return LawnGrass(
            name, description, price, quantity, country, germination_period, color
        )

    return _make


@pytest.fixture
def make_product():
    """Фабрика обычных товаров базового класса"""

    def _make(
        name="Игральная приставка",
        description="Не смартфон и не трава",
        price=10000.0,
        quantity=3,
    ):
        return Product(name, description, price, quantity)

    return _make


@pytest.fixture
def smartphone(make_smartphone):
    """Стандартный смартфон с ценой 180000 и остатком 5 шт"""
    return make_smartphone()


@pytest.fixture
def grass(make_grass):
    """Стандартный газон с ценой 500 и остатком 20 шт"""
    return make_grass()


@pytest.fixture
def category_smartphones(make_smartphone):
    """Категория из двух смартфонов: остаток 5 и 8 шт"""
    s1 = make_smartphone(price=180000.0, quantity=5)
    s2 = make_smartphone(
        name="Iphone 15",
        description="512GB, Gray space",
        price=210000.0,
        quantity=8,
        model="15",
        memory=512,
        color="Gray space",
    )
    return Category("Смартфоны", "Высокотехнологичные смартфоны", [s1, s2])


@pytest.fixture
def category_grass(make_grass):
    """Категория из двух видов газонной травы: остаток 20 и 15 шт"""
    g1 = make_grass(price=500.0, quantity=20)
    g2 = make_grass(
        name="Газонная трава 2",
        description="Выносливая трава",
        price=450.0,
        quantity=15,
        country="США",
        germination_period="5 дней",
        color="Темно-зеленый",
    )
    return Category("Газонная трава", "Различные виды газонной травы", [g1, g2])


@pytest.fixture
def no_input(monkeypatch):
    """input() не должен вызываться; если вызван — тест падает"""

    def _boom(*args):
        raise AssertionError("input() не должен вызываться")

    monkeypatch.setattr("builtins.input", _boom)


def test_children_are_subclasses_of_product():
    """Smartphone и LawnGrass - наследники Product"""
    assert issubclass(Smartphone, Product)
    assert issubclass(LawnGrass, Product)


def test_children_are_not_related_to_each_other():
    """Смартфон и газонная трава не являются наследниками друг друга"""
    assert not issubclass(Smartphone, LawnGrass)
    assert not issubclass(LawnGrass, Smartphone)


def test_instances_are_products(smartphone, grass):
    """Экземпляры наследников проходят проверку isinstance(product, Product)"""
    assert isinstance(smartphone, Product)
    assert isinstance(grass, Product)
    assert type(smartphone) is Smartphone
    assert type(grass) is LawnGrass


def test_smartphone_own_attributes(smartphone):
    """Смартфон хранит свои атрибуты: производительность, модель, память и цвет"""
    assert smartphone.efficiency == 95.5
    assert smartphone.model == "S23 Ultra"
    assert smartphone.memory == 256
    assert smartphone.color == "Серый"


@pytest.mark.parametrize(
    "efficiency, model, memory, color",
    [
        (98.2, "15", 512, "Gray space"),
        (90.3, "Note 11", 1024, "Синий"),
        (0.0, "", 0, ""),
    ],
)
def test_smartphone_attributes_variants(
    make_smartphone, efficiency, model, memory, color
):
    smartphone = make_smartphone(
        efficiency=efficiency, model=model, memory=memory, color=color
    )
    assert (smartphone.efficiency, smartphone.model) == (efficiency, model)
    assert (smartphone.memory, smartphone.color) == (memory, color)


def test_grass_own_attributes(grass):
    """Газонная трава хранит свои атрибуты: страну, срок прорастания и цвет"""
    assert grass.country == "Россия"
    assert grass.germination_period == "7 дней"
    assert grass.color == "Зеленый"


@pytest.mark.parametrize(
    "country, germination_period, color",
    [
        ("США", "5 дней", "Темно-зеленый"),
        ("Нидерланды", "10 дней", "Салатовый"),
    ],
)
def test_grass_attributes_variants(make_grass, country, germination_period, color):
    grass = make_grass(
        country=country, germination_period=germination_period, color=color
    )
    assert grass.country == country
    assert grass.germination_period == germination_period
    assert grass.color == color


def test_parent_attributes_are_set_by_parent_init(smartphone, grass):
    """Общие атрибуты задаёт __init__ родителя через super()"""
    assert smartphone.name == "Samsung Galaxy S23 Ultra"
    assert smartphone.description == "256GB, Серый цвет, 200MP камера"
    assert smartphone.quantity == 5
    assert grass.name == "Газонная трава"
    assert grass.quantity == 20


def test_price_is_private_of_parent_and_not_duplicated(smartphone):
    """Цена остаётся приватным атрибутом родителя, наследники его не переопределяют"""
    assert "_Product__price" in vars(smartphone)
    assert "_Smartphone__price" not in vars(smartphone)
    assert smartphone.price == 180000.0


def test_child_price_getter_inherited(smartphone, grass):
    """Геттер цены достаётся наследникам от Product"""
    assert Smartphone.price is Product.price
    assert smartphone.price == 180000.0
    assert grass.price == 500.0


def test_child_price_setter_rejects_non_positive(smartphone, capsys, no_input):
    """Ненулевая и неотрицательная цена принимается по правилу родителя"""
    smartphone.price = 0
    smartphone.price = -100.0
    assert smartphone.price == 180000.0
    printed = capsys.readouterr().out
    assert printed.count("Цена не должна быть нулевая или отрицательная") == 2


def test_child_price_setter_raises_price(smartphone, no_input):
    """Повышение цены не спрашивает подтверждения и работает в наследнике"""
    smartphone.price = 200000.0
    assert smartphone.price == 200000.0


def test_str_method_is_inherited_not_repeated(smartphone, grass):
    """__str__ не дублируется в наследниках: метод один — в Product"""
    assert Smartphone.__str__ is Product.__str__
    assert LawnGrass.__str__ is Product.__str__
    assert str(smartphone) == "Samsung Galaxy S23 Ultra, 180000.00 руб. Остаток: 5 шт."
    assert str(grass) == "Газонная трава, 500.00 руб. Остаток: 20 шт."


def test_new_product_of_parent_creates_product(make_product):
    """Обычные товары создаются как прежде, базовый Product доступен"""
    data = {
        "name": "Игральная приставка",
        "description": "Не смартфон и не трава",
        "price": 10000.0,
        "quantity": 3,
    }
    product = Product.new_product(data)
    assert type(product) is Product
    assert product.price == 10000.0


#  тест сложения товаров одного класса


def test_add_two_smartphones(make_smartphone):
    """Смартфоны складываются- сумма произведений цены на количество"""
    s1 = make_smartphone(price=180000.0, quantity=5)
    s2 = make_smartphone(name="Iphone 15", price=210000.0, quantity=8)
    assert s1 + s2 == 2580000.0
    assert not isinstance(s1 + s2, Product)


@pytest.mark.parametrize(
    "price_a, qty_a, price_b, qty_b, expected",
    [
        (500.0, 20, 450.0, 15, 16750.0),  # газон из условия задачи
        (500.0, 0, 450.0, 0, 0.0),  # товаров нет в наличии
        (100.0, 10, 200.0, 2, 1400.0),
    ],
)
def test_add_two_grasses(make_grass, price_a, qty_a, price_b, qty_b, expected):
    g1 = make_grass(name="Газонная трава", price=price_a, quantity=qty_a)
    g2 = make_grass(name="Газонная трава 2", price=price_b, quantity=qty_b)
    assert g1 + g2 == expected
    assert g2 + g1 == expected


def test_add_uses_type_not_isinstance(smartphone):
    """type() запрещает складывать базовый товар и его наследника"""
    plain = Product("Игральная приставка", "Не смартфон", 10000.0, 3)
    assert isinstance(smartphone, Product)
    with pytest.raises(TypeError):
        plain + smartphone
    with pytest.raises(TypeError):
        smartphone + plain


@pytest.mark.parametrize(
    "left, right",
    [
        ("smartphone", "grass"),
        ("grass", "smartphone"),
    ],
)
def test_add_forbids_different_classes(request, left, right):
    """Смартфон и газонная трава не складываются: TypeError"""
    a = request.getfixturevalue(left)
    b = request.getfixturevalue(right)
    with pytest.raises(TypeError):
        a + b


def test_add_same_classes_do_not_raise(smartphone, grass, category_smartphones):
    """Однотипные товары складываются без ошибки"""
    assert smartphone + category_smartphones._Category__products[1] == 2580000.0
    grass_copy = LawnGrass(
        grass.name,
        grass.description,
        grass.price,
        5,
        grass.country,
        grass.germination_period,
        grass.color,
    )
    assert grass + grass_copy == 500.0 * 25


@pytest.mark.parametrize("wrong", ["товар", 10, None, 0.0, {"name": "TV"}, [1, 2]])
def test_add_rejects_non_product(smartphone, grass, wrong):
    """Складывать можно только объекты товаров"""
    with pytest.raises(TypeError):
        smartphone + wrong
    with pytest.raises(TypeError):
        grass + wrong


def test_add_rejects_category(smartphone, category_grass):
    """Объект Category складывать с товаром нельзя"""
    with pytest.raises(TypeError):
        smartphone + category_grass


def test_add_does_not_change_operands(smartphone, grass):
    """Сложение не меняет цены и количество исходных товаров"""
    other = LawnGrass(
        "Газонная трава 2",
        "Выносливая трава",
        450.0,
        15,
        "США",
        "5 дней",
        "Темно-зеленый",
    )
    assert grass + other == 16750.0
    assert (grass.price, grass.quantity) == (500.0, 20)
    assert (other.price, other.quantity) == (450.0, 15)
    assert (smartphone.price, smartphone.quantity) == (180000.0, 5)


def test_category_init_accepts_children(category_smartphones, category_grass):
    """Категория принимает объекты наследников Product"""
    products = category_smartphones._Category__products
    assert all(isinstance(p, Product) for p in products)
    assert all(type(p) is Smartphone for p in products)
    assert all(type(p) is LawnGrass for p in category_grass._Category__products)


def test_category_init_rejects_non_product_items(make_smartphone):
    """Список категории не должен содержать посторонние объекты"""
    with pytest.raises(TypeError):
        Category("Смартфоны", "Описание", [make_smartphone(), "Газонная трава"])


@pytest.mark.parametrize(
    "wrong_products", ["не список", 10, None, {"name": "Категория"}]
)
def test_category_init_rejects_not_list(wrong_products):
    with pytest.raises(TypeError):
        Category("Категория", "Описание", wrong_products)


def test_add_product_accepts_smartphone(category_grass, make_smartphone):
    """В категорию добавляется объект наследника Product"""
    smartphone = make_smartphone()
    category_grass.add_product(smartphone)
    assert category_grass._Category__products[-1] is smartphone
    assert Category.product_count == 3


def test_add_product_accepts_plain_product(category_smartphones, make_product):
    """Товары, не относящиеся к Smartphone и LawnGrass, остаются объектами Product"""
    plain = make_product()
    category_smartphones.add_product(plain)
    stored = category_smartphones._Category__products[-1]
    assert type(stored) is Product
    assert isinstance(stored, Product)


@pytest.mark.parametrize(
    "wrong", ["Not a product", 10, None, 0.0, {"name": "Товар"}, (1, 2)]
)
def test_add_product_rejects_non_product(category_smartphones, wrong):
    """Посторонний объект в категорию не добавляется, вызывает TypeError"""
    with pytest.raises(TypeError):
        category_smartphones.add_product(wrong)
    assert Category.product_count == 2


def test_add_product_rejects_category(category_smartphones, category_grass):
    """Добавить категорию вместо товара нельзя"""
    with pytest.raises(TypeError):
        category_smartphones.add_product(category_grass)


def test_add_product_does_not_mix_categories(
    category_smartphones, category_grass, make_smartphone
):
    """Каждая категория хранит только свои списки товаров"""
    category_grass.add_product(
        make_smartphone(name="Iphone 15", price=210000.0, quantity=8)
    )
    assert len(category_smartphones._Category__products) == 2
    assert len(category_grass._Category__products) == 3


def test_category_counts_include_children(
    category_smartphones, category_grass, make_grass
):
    """Счётчики категорий считают и товары наследников"""
    assert Category.category_count == 2
    assert Category.product_count == 4
    category_grass.add_product(make_grass(name="Газонная трава 3", quantity=4))
    assert Category.product_count == 5


def test_products_getter_prints_children(category_grass):
    """Геттер категории печатает товары наследников через __str__ родителя"""
    expected = (
        "Газонная трава, 500.00 руб. Остаток: 20 шт.\n"
        "Газонная трава 2, 450.00 руб. Остаток: 15 шт.\n"
    )
    assert category_grass.products == expected


def test_category_str_counts_children(category_smartphones):
    """Строка категории считает остатки товаров наследников"""
    assert str(category_smartphones) == "Смартфоны, количество продуктов: 13 шт."


def test_category_of_children_is_iterable(category_smartphones, category_grass):
    """Категории с наследниками перебираются обычным циклом for"""
    assert [type(p) for p in category_smartphones] == [Smartphone, Smartphone]
    assert [p.name for p in category_grass] == ["Газонная трава", "Газонная трава 2"]


def test_iterator_over_category_of_children(category_smartphones):
    """Вспомогательный итератор работает с категорией наследников"""
    iterator = ProductIterator(category_smartphones)
    assert next(iterator) is category_smartphones._Category__products[0]
    assert next(iterator) is category_smartphones._Category__products[1]
    with pytest.raises(StopIteration):
        next(iterator)
