"""Тесты для новых возможностей main_16_2.py:
абстрактного базового класса BaseProduct, класса-миксина InfoMixin,
абстрактного общего предка BaseEntity для Category и Order и нового класса Order

Запуск из корня проекта:
    python -m pytest --cov=src.main_16_2 --cov-report=term-missing --cov-report=html
"""

import inspect
from abc import ABC

import pytest

from src.main_16_2 import (
    BaseEntity,
    BaseProduct,
    Category,
    InfoMixin,
    LawnGrass,
    Order,
    Product,
    Smartphone,
)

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
        name="Samsung Galaxy S23 Ultra",
        description="256GB, Серый цвет, 200MP камера",
        price=180000.0,
        quantity=5,
    ):
        return Product(name, description, price, quantity)

    return _make


@pytest.fixture
def product(make_product):
    """Стандартный товар с ценой 180000 и количеством 5"""
    return make_product()


@pytest.fixture
def make_smartphone():
    """Фабрика смартфонов: вызов с дефолтами"""

    def _make(
        name="Samsung Galaxy S23 Ultra",
        description="256GB",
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
def smartphone(make_smartphone):
    """Стандартный смартфон"""
    return make_smartphone()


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
            name,
            description,
            price,
            quantity,
            country,
            germination_period,
            color,
        )

    return _make


@pytest.fixture
def grass(make_grass):
    """Стандартный газон"""
    return make_grass()


@pytest.fixture
def category(make_product):
    """Категория из двух товаров: остаток 5 и 8 шт"""
    p1 = make_product(name="Samsung Galaxy S23 Ultra", price=180000.0, quantity=5)
    p2 = make_product(name="Iphone 15", price=210000.0, quantity=8)
    return Category("Смартфоны", "Описание категории", [p1, p2])


@pytest.fixture
def make_order(make_product):
    """Фабрика заказов: без товара берётся стандартный Iphone 15"""

    def _make(
        name="Заказ №1",
        description="Покупка товара",
        product=None,
        product_count=2,
    ):
        if product is None:
            product = make_product(
                name="Iphone 15", description="512GB", price=210000.0, quantity=8
            )
        return Order(name, description, product, product_count)

    return _make


@pytest.fixture
def order(make_order):
    """Стандартный заказ: 2 товара по 210000 итого 420000"""
    return make_order()


@pytest.fixture
def no_input(monkeypatch):
    """input() не должен вызываться, если вызван — тест падает"""

    def _boom(*args):
        raise AssertionError("input() не должен вызываться")

    monkeypatch.setattr("builtins.input", _boom)


#  тест абстрактного базового класса BaseProduct


def test_base_product_is_abstract():
    """BaseProduct построен на ABC и экземпляров не создаёт"""
    assert issubclass(BaseProduct, ABC)
    with pytest.raises(TypeError):
        BaseProduct("Продукт1", "Описание продукта", 1200, 10)


def test_base_product_declares_common_functionality():
    """В абстрактном классе описаны общие атрибуты и обязательные методы товара"""
    assert set(BaseProduct.__abstractmethods__) == {
        "price",
        "new_product",
        "__str__",
        "__add__",
    }
    assert getattr(BaseProduct.price, "__isabstractmethod__", False) is True
    assert getattr(BaseProduct.__str__, "__isabstractmethod__", False) is True
    assert getattr(BaseProduct.__add__, "__isabstractmethod__", False) is True
    assert set(BaseProduct.__annotations__) >= {
        "name",
        "description",
        "quantity",
        "price",
    }


@pytest.mark.parametrize(
    "cls", [Product, Smartphone, LawnGrass], ids=["Product", "Smartphone", "LawnGrass"]
)
def test_all_product_classes_are_base_product_children(cls):
    """Все классы продуктов наследуют абстрактный базовый класс"""
    assert issubclass(cls, BaseProduct)
    assert isinstance(BaseProduct, type)


@pytest.mark.parametrize(
    "cls", [Smartphone, LawnGrass], ids=["Smartphone", "LawnGrass"]
)
def test_children_inherit_only_product(cls):
    """Smartphone и LawnGrass наследуются только от Product"""
    assert cls.__bases__ == (Product,)
    assert issubclass(cls, BaseProduct)  # базовый класс приходит через Product


def test_product_implements_all_abstract_methods():
    """Product переопределил всё абстрактное, поэтому создаётся"""
    for name in BaseProduct.__abstractmethods__:
        member = inspect.getattr_static(Product, name, None)
        assert member is not None, f"Product не реализовал {name}"
        assert getattr(member, "__isabstractmethod__", False) is False


def test_shared_functionality_is_not_repeated_in_children():
    """Общая функциональность один раз описана в Product, наследники её берут"""
    assert Smartphone.price is Product.price
    assert LawnGrass.price is Product.price
    assert Smartphone.__str__ is Product.__str__
    assert LawnGrass.__add__ is Product.__add__
    assert Smartphone.new_product.__func__ is Product.new_product.__func__


def test_incomplete_subclass_of_base_product_cannot_be_created():
    """Класс без реализации части абстрактных методов не создаётся"""

    class BrokenProduct(BaseProduct):
        def __str__(self):
            return "сломанный товар"

    with pytest.raises(TypeError):
        BrokenProduct()


def test_complete_subclass_of_base_product_works():
    """Класс, реализовавший весь абстрактный интерфейс, работает"""

    class CustomProduct(BaseProduct):
        def __init__(self, name, description, price, quantity):
            self.name = name
            self.description = description
            self.quantity = quantity
            self._price = price

        @property
        def price(self):
            return self._price

        @classmethod
        def new_product(cls, product_data, products=None):
            return cls(**product_data)

        def __str__(self):
            return self.name

        def __add__(self, other):
            return self.price * self.quantity + other.price * other.quantity

    item = CustomProduct("Коврик", "Для дома", 500.0, 2)
    assert item.price == 500.0
    assert str(item) == "Коврик"
    assert item + item == 2000.0

    created = CustomProduct.new_product(
        {"name": "Товар", "description": "Описание", "price": 100.0, "quantity": 3}
    )
    assert isinstance(created, CustomProduct)
    assert created.quantity == 3


def test_base_product_is_not_parent_of_category_and_order(category, order):
    """Абстрактный класс товаров относится только к товарам"""
    assert not issubclass(Category, BaseProduct)
    assert not issubclass(Order, BaseProduct)
    assert not isinstance(category, BaseProduct)
    assert not isinstance(order, BaseProduct)


#  тест порядка наследования и места миксина в цепочке Product


def test_product_bases_list_mixin_first():
    """Миксин указан перед базовым классом: class Product(InfoMixin, BaseProduct)"""
    assert Product.__bases__ == (InfoMixin, BaseProduct)
    assert Product.__mro__ == (Product, InfoMixin, BaseProduct, ABC, object)


def test_children_take_mixin_through_product(smartphone, grass):
    """Наследники получают миксин и базовый класс через Product"""
    assert Smartphone.__mro__ == (
        Smartphone,
        Product,
        InfoMixin,
        BaseProduct,
        ABC,
        object,
    )
    assert LawnGrass.__mro__ == (
        LawnGrass,
        Product,
        InfoMixin,
        BaseProduct,
        ABC,
        object,
    )


def test_mixin_is_not_a_product():
    """Миксин сам по себе не является классом продукта"""
    assert not issubclass(InfoMixin, BaseProduct)
    assert not issubclass(InfoMixin, Product)


#  тест класса-миксина InfoMixin


def test_mixin_prints_class_and_parameters(capsys):
    """При создании объекта печатается класс и все параметры, как в примере задания"""
    Product("Продукт1", "Описание продукта", 1200, 10)
    printed = capsys.readouterr().out
    assert (
        printed == "Создан объект: Product('Продукт1', 'Описание продукта', 1200, 10)\n"
    )


def test_mixin_prints_real_class_of_children(capsys):
    """Для наследников печатается их собственный класс, а не Product"""
    smartphone = Smartphone(
        "Samsung Galaxy S23 Ultra",
        "256GB",
        180000.0,
        5,
        95.5,
        "S23 Ultra",
        256,
        "Серый",
    )
    grass = LawnGrass(
        "Газонная трава", "Элитная трава", 500.0, 20, "Россия", "7 дней", "Зеленый"
    )
    printed = capsys.readouterr().out
    assert (
        "Создан объект: Smartphone('Samsung Galaxy S23 Ultra', '256GB', 180000.0, 5, "
        "95.5, 'S23 Ultra', 256, 'Серый')\n" in printed
    )
    assert (
        "Создан объект: LawnGrass('Газонная трава', 'Элитная трава', 500.0, 20, "
        "'Россия', '7 дней', 'Зеленый')\n" in printed
    )
    assert smartphone.name == "Samsung Galaxy S23 Ultra"
    assert grass.country == "Россия"


@pytest.mark.parametrize(
    "args, kwargs, expected",
    [
        (
            ("Товар", "Описание"),
            {"price": 100.0, "quantity": 2},
            "Создан объект: Product('Товар', 'Описание', price=100.0, quantity=2)",
        ),
        (
            (),
            {
                "name": "Товар",
                "description": "Описание",
                "price": 100.0,
                "quantity": 2,
            },
            "Создан объект: Product(name='Товар', description='Описание', price=100.0, quantity=2)",
        ),
    ],
)
def test_mixin_prints_positional_and_keyword_arguments(capsys, args, kwargs, expected):
    """Миксин печатает и позиционные и именованные аргументы создания"""
    Product(*args, **kwargs)
    assert capsys.readouterr().out == expected + "\n"


def test_mixin_prints_even_when_creation_fails(capsys):
    """Конструктор миксина работает до __init__, поэтому печать будет и при ошибке"""
    with pytest.raises(TypeError):
        Product()
    assert capsys.readouterr().out == "Создан объект: Product()\n"


def test_mixin_prints_once_per_object(capsys):
    """На каждый созданный объект - ровно одна строка"""
    Product("Товар 1", "Описание", 100.0, 1)
    Product("Товар 2", "Описание", 200.0, 2)
    printed = capsys.readouterr().out
    assert printed.count("Создан объект: Product(") == 2


def test_mixin_prints_on_factory_creation(capsys):
    """Фабричный метод new_product тоже создаёт объект через __new__ миксина"""
    Product.new_product(
        {"name": "Товар", "description": "Описание", "price": 100.0, "quantity": 3}
    )
    printed = capsys.readouterr().out
    assert printed == "Создан объект: Product('Товар', 'Описание', 100.0, 3)\n"


def test_mixin_does_not_change_object_state(product):
    """Миксин ничего не меняет в аргументах: объект создан как прежде"""
    assert (
        product.name,
        product.description,
        product.price,
        product.quantity,
    ) == ("Samsung Galaxy S23 Ultra", "256GB, Серый цвет, 200MP камера", 180000.0, 5)


def test_mixin_keeps_parents_initialization_working(capsys):
    """super() в миксине не ломает инициализацию остальных родителей"""

    class Base:
        def __init__(self, value):
            self.value = value

    class Child(InfoMixin, Base):
        pass

    item = Child(7)
    assert item.value == 7
    assert capsys.readouterr().out == "Создан объект: Child(7)\n"


def test_category_and_order_are_not_logged(capsys, product):
    """Миксин в цепочке только у Product: категория и заказ ничего не печатают"""
    capsys.readouterr()  # отбрасываем вывод товаров, созданных в фикстурах
    Category("Категория", "Описание", [product])
    Order("Заказ", "Описание", product, 1)
    assert capsys.readouterr().out == ""


#  тест поведения Product после добавления абстрактного родителя


def test_product_attributes_and_price_work(product, no_input):
    """Общие атрибуты и свойство price работают как раньше"""
    assert product.name == "Samsung Galaxy S23 Ultra"
    assert product.quantity == 5
    assert product.price == 180000.0
    product.price = 200000.0
    assert product.price == 200000.0
    assert "_Product__price" in vars(product)


def test_price_of_child_is_still_private_of_product(smartphone):
    """Цена остаётся приватным атрибутом Product, наследники её не дублируют"""
    assert "_Product__price" in vars(smartphone)
    assert "_Smartphone__price" not in vars(smartphone)
    assert smartphone.price == 180000.0


def test_non_positive_price_is_rejected(product, capsys, no_input):
    """Правило положительной цены унаследовано без изменений"""
    product.price = 0
    assert product.price == 180000.0
    assert "Цена не должна быть нулевая или отрицательная" in capsys.readouterr().out


def test_str_of_products_is_inherited(product, smartphone, grass):
    """Строковое представление общее: описано в Product а не в наследниках"""
    assert str(product) == "Samsung Galaxy S23 Ultra, 180000.00 руб. Остаток: 5 шт."
    assert str(smartphone) == "Samsung Galaxy S23 Ultra, 180000.00 руб. Остаток: 5 шт."
    assert str(grass) == "Газонная трава, 500.00 руб. Остаток: 20 шт."


def test_add_still_works_only_between_same_classes(make_product, smartphone, grass):
    """Ограничение сложения из ДЗ 16.1 сохранено"""
    other_grass = LawnGrass(
        "Газонная трава 2", "Выносливая", 450.0, 15, "США", "5 дней", "Темно-зеленый"
    )
    assert grass + other_grass == 16750.0

    plain = make_product(name="Игральная приставка", price=10000.0, quantity=3)
    with pytest.raises(TypeError):
        plain + smartphone
    with pytest.raises(TypeError):
        smartphone + plain


def test_new_product_factory_still_merges_products(make_product):
    """Фабричный метод new_product по-прежнему складывает одинаковые товары"""
    products = [make_product(name="Товар", price=100.0, quantity=3)]
    created = Product.new_product(
        {"name": "Товар", "description": "Описание", "price": 120.0, "quantity": 2},
        products,
    )
    assert created is products[0]
    assert created.quantity == 5
    assert created.price == 120.0


#  тест абстрактного общего предка Category и Order


def test_base_entity_is_abstract():
    """BaseEntity - абстрактный класс, общих свойств у него не меньше, чем __str__"""
    assert issubclass(BaseEntity, ABC)
    assert set(BaseEntity.__abstractmethods__) == {"__str__"}
    with pytest.raises(TypeError):
        BaseEntity("Заказ №1", "Покупка товара")


@pytest.mark.parametrize("cls", [Category, Order], ids=["Category", "Order"])
def test_category_and_order_inherit_base_entity(cls):
    """Категория и заказ наследуют общие name и description из BaseEntity"""
    assert issubclass(cls, BaseEntity)
    assert set(cls.__annotations__) >= {"name", "description"}


def test_category_and_order_are_not_related(category, order):
    """Категория и заказ не являются наследниками друг друга"""
    assert not issubclass(Category, Order)
    assert not issubclass(Order, Category)
    assert not isinstance(category, Order)
    assert not isinstance(order, Category)


def test_subclass_of_base_entity_without_str_cannot_be_created():
    """Без __str__ наследник BaseEntity остаётся абстрактным"""

    class NoStrRow(BaseEntity):
        pass

    with pytest.raises(TypeError):
        NoStrRow("Строка", "Описание")


def test_subclass_of_base_entity_with_str_works():
    """Наследник реализовавший __str__ создаётся и работает"""

    class Row(BaseEntity):
        def __init__(self, name, description):
            self.name = name
            self.description = description

        def __str__(self):
            return self.name

    assert str(Row("Строка", "Описание")) == "Строка"


#  тест неизменности поведения Category


def test_category_keeps_its_behaviour(category, make_product):
    """Категория по-прежнему считает товары и отдаёт их список"""
    assert category.name == "Смартфоны"
    assert category.description == "Описание категории"
    assert str(category) == "Смартфоны, количество продуктов: 13 шт."
    assert category.products == (
        "Samsung Galaxy S23 Ultra, 180000.00 руб. Остаток: 5 шт.\n"
        "Iphone 15, 210000.00 руб. Остаток: 8 шт.\n"
    )
    assert [p.name for p in category] == ["Samsung Galaxy S23 Ultra", "Iphone 15"]

    category.add_product(make_product(name='55" QLED 4K', price=123000.0, quantity=7))
    assert Category.category_count == 1
    assert Category.product_count == 3
    assert str(category) == "Смартфоны, количество продуктов: 20 шт."


#  тест класса Order


def test_order_stores_single_product_and_count(product, make_order):
    """Заказ хранит один товар и его количество"""
    order = make_order(product=product, product_count=3)
    assert order.name == "Заказ №1"
    assert order.description == "Покупка товара"
    assert order.product is product
    assert isinstance(order.product, Product)
    assert order.product_count == 3


def test_order_has_only_one_product(order):
    """В заказе ровно один товар"""
    assert isinstance(order.product, Product)
    assert vars(order).get("_Order__product") is order.product


@pytest.mark.parametrize(
    "price, product_count, expected",
    [
        (210000.0, 2, 420000.0),
        (180000.0, 5, 900000.0),
        (80.0, 15, 1200.0),
        (31000.0, 1, 31000.0),
    ],
)
def test_total_cost_is_price_times_count(
    make_product, make_order, price, product_count, expected
):
    """Итоговая стоимость - цена товара умноженная на количество в заказе"""
    item = make_product(name="Товар", price=price, quantity=20)
    order = make_order(product=item, product_count=product_count)
    assert order.total_cost == expected


def test_total_cost_uses_actual_price(order, no_input):
    """Итоговая стоимость пересчитывается при изменении цены товара"""
    assert order.total_cost == 420000.0
    order.product.price = 250000.0
    assert order.total_cost == 500000.0


def test_order_does_not_change_product_stock(product, make_order):
    """Заказ не списывает товар со склада"""
    order = make_order(product=product, product_count=4)
    assert product.quantity == 5
    assert order.product_count == 4


def test_order_fields_are_private(make_order, product):
    """Товар и количество хранятся в приватных атрибутах"""
    order = make_order(product=product)
    assert "_Order__product" in vars(order)
    assert "_Order__product_count" in vars(order)
    assert "product" not in vars(order)
    assert "product_count" not in vars(order)


@pytest.mark.parametrize(
    "attr, value",
    [
        ("product", "другой товар"),
        ("product_count", 10),
        ("total_cost", 100500.0),
    ],
)
def test_order_properties_are_read_only(order, attr, value):
    """Свойства заказа только для чтения"""
    with pytest.raises(AttributeError):
        setattr(order, attr, value)


@pytest.mark.parametrize("kind", ["smartphone", "grass"])
def test_order_accepts_product_children(request, make_order, kind):
    """В заказе можно указать смартфон или газонную траву"""
    item = request.getfixturevalue(kind)
    order = make_order(product=item, product_count=2)
    assert order.product is item
    assert order.total_cost == item.price * 2


@pytest.mark.parametrize("wrong", ["товар", 10, None, 0.0, {"name": "Товар"}, [1, 2]])
def test_order_rejects_non_product(wrong):
    """Заказ принимает только объекты продуктов"""
    with pytest.raises(TypeError):
        Order("Заказ №1", "Покупка товара", wrong, 2)


def test_order_rejects_category(product, category, make_order):
    """Категорию вместо товара в заказ положить нельзя"""
    with pytest.raises(TypeError):
        make_order(product=category)


@pytest.mark.parametrize("wrong_count", [0, -1, -100, 1.5, "2", None])
def test_order_rejects_bad_product_count(product, make_order, wrong_count):
    """Количество товара должно быть положительным целым числом"""
    with pytest.raises(TypeError):
        make_order(product=product, product_count=wrong_count)


def test_order_requires_all_arguments():
    """Заказ без товара и количества не создаётся"""
    with pytest.raises(TypeError):
        Order("Заказ №1", "Покупка товара")


def test_order_str_shows_product_count_and_total(make_product, make_order):
    """Строка заказа содержит название, товар, количество и итоговую стоимость"""
    item = make_product(
        name="Iphone 15", description="512GB", price=210000.0, quantity=8
    )
    order = make_order(
        name="Заказ №7", description="Покупка", product=item, product_count=2
    )
    assert str(order) == (
        "Заказ №7, Товар: Iphone 15 - 2 шт., Итоговая стоимость: 420000.00 руб."
    )


def test_orders_are_independent(make_product, make_order):
    """Каждый заказ считает свою стоимость по своему товару"""
    p1 = make_product(name="Товар 1", price=100.0, quantity=10)
    p2 = make_product(name="Товар 2", price=200.0, quantity=4)
    o1 = make_order(name="Заказ 1", product=p1, product_count=2)
    o2 = make_order(name="Заказ 2", product=p2, product_count=3)
    assert (o1.total_cost, o2.total_cost) == (200.0, 600.0)
    assert o1.product is not o2.product


def test_order_does_not_change_category_counters(product, make_order):
    """Заказы не влияют на счётчики категорий"""
    make_order(product=product)
    assert Category.category_count == 0
    assert Category.product_count == 0


def test_order_is_not_a_product_and_category_is_not_order(category, order):
    """Проверки типов строгие: заказ не товар, категория не заказ"""
    assert not isinstance(order, Product)
    assert not isinstance(order, Category)
    assert not isinstance(category, Order)
    assert not isinstance(category, Product)
