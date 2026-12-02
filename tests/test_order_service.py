
import pytest

from app import create_app
from app.extensions import db

from app.models import (
    User,
    Category,
    Supplier,
    Product
)

from app.repositories import ProductRepository

from app.services.order_service import OrderService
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
            name="Test Admin",
            email="admin@example.com",
            role="admin"
        )

        user.set_password("Test123!")

        category = Category(name="Beverages")
        supplier = Supplier(name="Test Supplier")

        db.session.add_all([
            user, category, supplier
        ])

        db.session.flush()

        water = Product(
            name="Water",
            sku="TEST001",
            category_id=category.category_id,
            supplier_id=supplier.supplier_id,
            unit_price=10,
            quantity=10,
            reorder_level=5
        )

        coffee = Product(
            name="Coffee",
            sku="TEST002",
            category_id=category.category_id,
            supplier_id=supplier.supplier_id,
            unit_price=100,
            quantity=3,
            reorder_level=5
        )

        db.session.add_all([water, coffee])
        db.session.commit()

        data = {
            "supplier_id": supplier.supplier_id,
            "items": [
                {
                    "product_id": water.product_id,
                    "quantity": 5,
                    "unit_cost": 8
                },
                {
                    "product_id": coffee.product_id,
                    "quantity": 10,
                    "unit_cost": 70
                }
            ]
        }

        yield data, user.user_id

        db.session.remove()
        db.drop_all()


def test_create_order(inventory):

    data, user_id = inventory

    order = OrderService.createOrder(data, user_id)

    assert order.status == "Draft"
    assert len(order.items) == 2
    assert OrderService.getOrderTotal(order.order_id) == 740


def test_send_order(inventory):

    data, user_id = inventory

    order = OrderService.createOrder(data, user_id)

    order = OrderService.updateStatus(
        order.order_id, "Sent"
    )

    assert order.status == "Sent"


def test_cancel_order(inventory):

    data, user_id = inventory

    order = OrderService.createOrder(data, user_id)

    order = OrderService.updateStatus(
        order.order_id, "Cancelled"
    )

    assert order.status == "Cancelled"


def test_receive_order(inventory):

    data, user_id = inventory

    order = OrderService.createOrder(data, user_id)

    order_id = order.order_id

    OrderService.updateStatus(order_id, "Sent")

    order = OrderService.receiveOrder(
        order_id, user_id
    )

    water = ProductRepository.findById(
        data["items"][0]["product_id"]
    )

    coffee = ProductRepository.findById(
        data["items"][1]["product_id"]
    )

    assert order.status == "Received"
    assert order.received_at is not None

    assert water.quantity == 15
    assert coffee.quantity == 13

    assert len(StockService.getMovements()) == 2


def test_receive_draft_rejected(inventory):

    data, user_id = inventory

    order = OrderService.createOrder(data, user_id)

    with pytest.raises(ValueError):

        OrderService.receiveOrder(
            order.order_id, user_id
        )

    assert len(StockService.getMovements()) == 0


def test_duplicate_reception_rejected(inventory):

    data, user_id = inventory

    order = OrderService.createOrder(data, user_id)

    order_id = order.order_id

    OrderService.updateStatus(order_id, "Sent")

    OrderService.receiveOrder(order_id, user_id)

    with pytest.raises(ValueError):

        OrderService.receiveOrder(
            order_id, user_id
        )

    water = ProductRepository.findById(
        data["items"][0]["product_id"]
    )

    assert water.quantity == 15
    assert len(StockService.getMovements()) == 2


def test_empty_order_rejected(inventory):

    data, user_id = inventory

    data["items"] = []

    with pytest.raises(ValueError):

        OrderService.createOrder(data, user_id)

    assert len(OrderService.getOrders()) == 0


def test_receive_rollback(inventory, monkeypatch):

    data, user_id = inventory

    order = OrderService.createOrder(data, user_id)

    order_id = order.order_id

    OrderService.updateStatus(order_id, "Sent")

    original_delivery = StockService.recordDelivery

    def failing_delivery(
        product_id, quantity, user_id, commit=True
    ):

        if product_id == data["items"][1]["product_id"]:
            raise ValueError("Simulated delivery failure.")

        return original_delivery(
            product_id, quantity, user_id, commit
        )

    monkeypatch.setattr(
        StockService,
        "recordDelivery",
        failing_delivery
    )

    with pytest.raises(
        ValueError, match="Simulated delivery failure"
    ):

        OrderService.receiveOrder(order_id, user_id)

    water = ProductRepository.findById(
        data["items"][0]["product_id"]
    )

    coffee = ProductRepository.findById(
        data["items"][1]["product_id"]
    )

    order = OrderService.getOrderById(order_id)

    assert water.quantity == 10
    assert coffee.quantity == 3
    assert order.status == "Sent"
    assert order.received_at is None
    assert len(StockService.getMovements()) == 0
