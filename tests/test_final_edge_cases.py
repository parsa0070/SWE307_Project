
import pytest

from contextlib import nullcontext
from types import SimpleNamespace
from sqlalchemy.exc import IntegrityError

from app import create_app
from app.auth import load_user
from app.extensions import db
from app.models import PurchaseOrder, User
from app.repositories import (
    OrderRepository,
    UserRepository,
    Transaction,
)
from app.services import ProductService, OrderService
from config import Config


class EdgeCaseConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    SECRET_KEY = "edge-case-testing-key"


@pytest.fixture
def client():
    application = create_app(EdgeCaseConfig)

    with application.app_context():
        db.create_all()

        admin = User(
            name="Test Administrator",
            email="edgecase@example.com",
            role="admin"
        )
        admin.set_password("Test123!")
        db.session.add(admin)
        db.session.commit()

        yield application.test_client()

        db.session.remove()
        db.drop_all()


# 1. Invalid session user ID

@pytest.mark.parametrize("user_id", ["invalid", None])
def test_invalid_session_user_id(user_id):
    assert load_user(user_id) is None


# 2. Reject cancellation of completed orders

@pytest.mark.parametrize("status", ["Received", "Cancelled"])
def test_cancel_ineligible_order(status):
    order = PurchaseOrder(status=status)

    with pytest.raises(
        ValueError,
        match="This order cannot be cancelled."
    ):
        order.cancel()

    assert order.status == status


# 3. Invalid password type

def test_login_invalid_password_type(client):
    response = client.post(
        "/login",
        json={
            "email": "edgecase@example.com",
            "password": 123456
        }
    )

    assert response.status_code == 400
    assert response.get_json()["error"] == (
        "Password is required."
    )


# 4. Empty login credentials

@pytest.mark.parametrize(
    "email,password",
    [("", "Test123!"), ("edgecase@example.com", "")]
)
def test_login_empty_credentials(client, email, password):
    response = client.post(
        "/login",
        json={"email": email, "password": password}
    )

    assert response.status_code == 400
    assert response.get_json()["error"] == (
        "Email and password are required."
    )


# 5. Category deletion integrity error

def test_category_delete_integrity_error(client, monkeypatch):
    login = client.post(
        "/login",
        json={
            "email": "edgecase@example.com",
            "password": "Test123!"
        }
    )

    assert login.status_code == 200

    def fail_delete(category_id):
        raise IntegrityError(
            "DELETE", {}, Exception("Foreign key violation")
        )

    monkeypatch.setattr(
        ProductService,
        "deleteCategory",
        staticmethod(fail_delete)
    )

    response = client.delete("/categories/1")

    assert response.status_code == 400
    assert response.get_json()["error"] == (
        "Cannot delete a category with existing dependencies."
    )


# 6. Supplier deletion integrity error

def test_supplier_delete_integrity_error(client, monkeypatch):
    login = client.post(
        "/login",
        json={
            "email": "edgecase@example.com",
            "password": "Test123!"
        }
    )

    assert login.status_code == 200

    def fail_delete(supplier_id):
        raise IntegrityError(
            "DELETE", {}, Exception("Foreign key violation")
        )

    monkeypatch.setattr(
        ProductService,
        "deleteSupplier",
        staticmethod(fail_delete)
    )

    response = client.delete("/suppliers/1")

    assert response.status_code == 400
    assert response.get_json()["error"] == (
        "Cannot delete a supplier with existing dependencies."
    )


# 7. Receiving an order with a nonexistent user

def test_receive_order_missing_user(monkeypatch):
    order = PurchaseOrder(status="Sent")

    monkeypatch.setattr(
        Transaction, "atomic", staticmethod(nullcontext)
    )

    monkeypatch.setattr(
        OrderService,
        "getOrderById",
        staticmethod(lambda order_id: order)
    )

    monkeypatch.setattr(
        UserRepository,
        "findById",
        staticmethod(lambda user_id: None)
    )

    with pytest.raises(LookupError, match="User not found."):
        OrderService.receiveOrder(1, 999999)

    assert order.status == "Sent"


# 8. Receiving an order without items

def test_receive_empty_order(monkeypatch):
    order = PurchaseOrder(status="Sent")

    monkeypatch.setattr(
        Transaction, "atomic", staticmethod(nullcontext)
    )

    monkeypatch.setattr(
        OrderService,
        "getOrderById",
        staticmethod(lambda order_id: order)
    )

    monkeypatch.setattr(
        UserRepository,
        "findById",
        staticmethod(lambda user_id: SimpleNamespace(user_id=1))
    )

    monkeypatch.setattr(
        OrderRepository,
        "findItems",
        staticmethod(lambda order_id: [])
    )

    with pytest.raises(
        ValueError,
        match="Order contains no items."
    ):
        OrderService.receiveOrder(1, 1)

    assert order.status == "Sent"


# 9. Excessively long text

def test_validate_text_maximum_length():
    with pytest.raises(ValueError, match="Name is too long."):
        ProductService.validateText("A" * 151, "Name", 150)


# 10. Reject receiving orders that are not Sent

@pytest.mark.parametrize(
    "status", ["Draft", "Received", "Cancelled"]
)
def test_receive_ineligible_order(status):
    order = PurchaseOrder(status=status)

    with pytest.raises(
        ValueError,
        match="Only sent orders can be received."
    ):
        order.receive()

    assert order.status == status
    assert order.received_at is None


# 11. Verify low-stock service delegation

def test_get_low_stock_products(monkeypatch):
    from app.repositories import ProductRepository

    expected = [
        SimpleNamespace(
            name="Test Product",
            quantity=2,
            reorder_level=5
        )
    ]

    monkeypatch.setattr(
        ProductRepository,
        "findLowStock",
        staticmethod(lambda: expected)
    )

    result = ProductService.getLowStockProducts()

    assert result == expected
    assert len(result) == 1
    assert result[0].quantity <= result[0].reorder_level
