
import pytest

from app import create_app
from app.extensions import db
from app.models import User, Category, Supplier, Product
from app.repositories import ProductRepository
from app.services.stock_service import StockService


class TestConfig:
    TESTING = True
    SECRET_KEY = "testing-only"
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    SQLALCHEMY_TRACK_MODIFICATIONS = False


@pytest.fixture
def inventory():

    app = create_app(TestConfig)

    with app.app_context():

        user = User(
            name="Test Staff",
            email="staff@example.com",
            role="staff"
        )

        user.set_password("Test123!")

        category = Category(name="Beverages")
        supplier = Supplier(name="Test Supplier")

        db.session.add_all([user, category, supplier])
        db.session.flush()

        product = Product(
            name="Test Water",
            sku="TEST001",
            category_id=category.category_id,
            supplier_id=supplier.supplier_id,
            unit_price=10,
            quantity=10,
            reorder_level=5
        )

        db.session.add(product)
        db.session.commit()

        yield product.product_id, user.user_id

        db.session.remove()
        db.drop_all()


def test_delivery(inventory):

    product_id, user_id = inventory

    result = StockService.recordDelivery(
        product_id, 5, user_id
    )

    assert result["new_quantity"] == 15
    assert result["low_stock"] is False

    movements = StockService.getMovements(product_id)

    assert len(movements) == 1
    assert movements[0].type == "IN"
    assert movements[0].quantity == 5


def test_sale(inventory):

    product_id, user_id = inventory

    result = StockService.recordSale(
        product_id, 3, user_id
    )

    assert result["new_quantity"] == 7
    assert result["low_stock"] is False

    movements = StockService.getMovements(product_id)

    assert len(movements) == 1
    assert movements[0].type == "OUT"


def test_insufficient_stock(inventory):

    product_id, user_id = inventory

    with pytest.raises(ValueError, match="Insufficient stock"):
        StockService.recordSale(
            product_id, 20, user_id
        )

    product = ProductRepository.findById(product_id)

    assert product.quantity == 10
    assert StockService.getMovements(product_id) == []


def test_low_stock(inventory):

    product_id, user_id = inventory

    result = StockService.recordSale(
        product_id, 6, user_id
    )

    assert result["new_quantity"] == 4
    assert result["low_stock"] is True


def test_equal_reorder_level(inventory):

    product_id, user_id = inventory

    result = StockService.recordSale(
        product_id, 5, user_id
    )

    assert result["new_quantity"] == 5
    assert result["low_stock"] is True


def test_invalid_quantity(inventory):

    product_id, user_id = inventory

    with pytest.raises(ValueError):
        StockService.recordDelivery(
            product_id, -5, user_id
        )

    with pytest.raises(ValueError):
        StockService.recordSale(
            product_id, 0, user_id
        )

    product = ProductRepository.findById(product_id)

    assert product.quantity == 10
    assert StockService.getMovements(product_id) == []
