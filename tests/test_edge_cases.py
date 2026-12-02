
from decimal import Decimal

import pytest

from app import create_app
from app.extensions import db
from app.models import User, Category, Supplier, Product
from app.services import (
    AuthService,
    ProductService,
    StockService,
    OrderService
)
from app.repositories import (
    UserRepository,
    OrderRepository,
    StockMovementRepository,
    Transaction
)


class TestConfig:
    TESTING = True
    SECRET_KEY = "testing-only"
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    SQLALCHEMY_TRACK_MODIFICATIONS = False


@pytest.fixture
def inventory():

    app = create_app(TestConfig)

    with app.app_context():

        admin = User(
            name="Test Admin",
            email="admin@example.com",
            role="admin"
        )

        admin.set_password("Admin123!")

        category = Category(name="Beverages")

        supplier = Supplier(name="Supplier A")
        other_supplier = Supplier(name="Supplier B")

        db.session.add_all([
            admin,
            category,
            supplier,
            other_supplier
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
            supplier_id=other_supplier.supplier_id,
            unit_price=100,
            quantity=3,
            reorder_level=5
        )

        db.session.add_all([water, coffee])
        db.session.commit()

        ids = {
            "user_id": admin.user_id,
            "category_id": category.category_id,
            "supplier_id": supplier.supplier_id,
            "other_supplier_id": other_supplier.supplier_id,
            "product_id": water.product_id,
            "other_product_id": coffee.product_id
        }

    yield app, app.test_client(), ids

    with app.app_context():
        db.session.remove()
        db.drop_all()


def login(client):

    response = client.post("/login", json={
        "email": "admin@example.com",
        "password": "Admin123!"
    })

    assert response.status_code == 200


def product_data(ids):

    return {
        "name": "Orange Juice",
        "sku": "TEST003",
        "category_id": ids["category_id"],
        "supplier_id": ids["supplier_id"],
        "unit_price": 25,
        "quantity": 10,
        "reorder_level": 5
    }


def order_data(ids):

    return {
        "supplier_id": ids["supplier_id"],
        "items": [
            {
                "product_id": ids["product_id"],
                "quantity": 5,
                "unit_cost": 8
            }
        ]
    }


# -----------------------------------------
# Application health
# -----------------------------------------

@pytest.mark.parametrize("endpoint", ["/", "/health"])
def test_application_health(inventory, endpoint):

    app, client, ids = inventory

    response = client.get(endpoint)

    assert response.status_code == 200
    assert response.is_json


# -----------------------------------------
# Price and text validation
# -----------------------------------------

@pytest.mark.parametrize(
    "price",
    [
        -1,
        "NaN",
        "Infinity",
        "invalid",
        None,
        "100000000",
        "12.345"
    ]
)
def test_invalid_price(price):

    with pytest.raises(ValueError):
        ProductService.validatePrice(price)


def test_valid_decimal_price():

    result = ProductService.validatePrice("12.50")

    assert result == Decimal("12.50")


def test_text_too_long():

    with pytest.raises(ValueError, match="too long"):

        ProductService.validateText(
            "A" * 151, "Name", 150
        )


@pytest.mark.parametrize(
    "value",
    [True, False, 1.5, "5", None, -1]
)
def test_invalid_integer(value):

    with pytest.raises(ValueError):

        ProductService.validateInteger(
            value, "Quantity", 1
        )


# -----------------------------------------
# Product service validation
# -----------------------------------------

@pytest.mark.parametrize(
    "field",
    ["category_id", "supplier_id"]
)
def test_missing_product_reference(inventory, field):

    app, client, ids = inventory

    login(client)

    data = product_data(ids)

    data[field] = 99999

    response = client.post("/products", json=data)

    assert response.status_code == 404

    assert len(client.get("/products").get_json()) == 2


def test_duplicate_sku_on_update(inventory):

    app, client, ids = inventory

    login(client)

    response = client.put(
        f"/products/{ids['product_id']}",
        json={"sku": "TEST002"}
    )

    assert response.status_code == 400

    assert response.get_json()["error"] == (
        "SKU already exists."
    )


def test_delete_missing_product(inventory):

    app, client, ids = inventory

    login(client)

    response = client.delete("/products/99999")

    assert response.status_code == 404


@pytest.mark.parametrize(
    "method",
    [
        ProductService.addProduct,
        ProductService.addCategory,
        ProductService.addSupplier
    ]
)
def test_invalid_service_data(method):

    with pytest.raises(ValueError):

        method(None)


def test_invalid_update_data():

    with pytest.raises(ValueError):

        ProductService.updateProduct(1, None)


# -----------------------------------------
# Malformed API requests
# -----------------------------------------

@pytest.mark.parametrize(
    "method, endpoint",
    [
        ("POST", "/products"),
        ("PUT", "/products/1"),
        ("POST", "/categories"),
        ("POST", "/suppliers"),
        ("POST", "/stock/in"),
        ("POST", "/stock/out"),
        ("POST", "/orders"),
        ("PUT", "/orders/1/status")
    ]
)
def test_invalid_json_body(
    inventory, method, endpoint
):

    app, client, ids = inventory

    login(client)

    response = client.open(
        endpoint,
        method=method,
        data="invalid JSON",
        content_type="application/json"
    )

    assert response.status_code == 400
    assert "error" in response.get_json()


# -----------------------------------------
# Order validation
# -----------------------------------------

def test_order_missing_supplier(inventory):

    app, client, ids = inventory

    login(client)

    data = order_data(ids)
    data["supplier_id"] = 99999

    response = client.post("/orders", json=data)

    assert response.status_code == 404
    assert client.get("/orders").get_json() == []


def test_order_missing_product(inventory):

    app, client, ids = inventory

    login(client)

    data = order_data(ids)

    data["items"][0]["product_id"] = 99999

    response = client.post("/orders", json=data)

    assert response.status_code == 404
    assert client.get("/orders").get_json() == []


def test_order_supplier_mismatch(inventory):

    app, client, ids = inventory

    login(client)

    data = order_data(ids)

    data["items"][0]["product_id"] = (
        ids["other_product_id"]
    )

    response = client.post("/orders", json=data)

    assert response.status_code == 400
    assert client.get("/orders").get_json() == []


def test_duplicate_order_product(inventory):

    app, client, ids = inventory

    login(client)

    data = order_data(ids)

    data["items"].append(
        data["items"][0].copy()
    )

    response = client.post("/orders", json=data)

    assert response.status_code == 400
    assert client.get("/orders").get_json() == []


def test_invalid_order_item(inventory):

    app, client, ids = inventory

    login(client)

    data = order_data(ids)

    data["items"] = ["invalid item"]

    response = client.post("/orders", json=data)

    assert response.status_code == 400
    assert client.get("/orders").get_json() == []


def test_invalid_order_service_data():

    with pytest.raises(ValueError):

        OrderService.createOrder(None, 1)


def test_order_unknown_user(inventory):

    app, client, ids = inventory

    with app.app_context():

        with pytest.raises(LookupError):

            OrderService.createOrder(
                order_data(ids), 99999
            )

        assert OrderService.getOrders() == []


def test_update_missing_order(inventory):

    app, client, ids = inventory

    login(client)

    response = client.put(
        "/orders/99999/status",
        json={"status": "Sent"}
    )

    assert response.status_code == 404


def test_send_order_twice(inventory):

    app, client, ids = inventory

    login(client)

    created = client.post(
        "/orders",
        json=order_data(ids)
    )

    assert created.status_code == 201

    order_id = created.get_json()["id"]

    first = client.put(
        f"/orders/{order_id}/status",
        json={"status": "Sent"}
    )

    second = client.put(
        f"/orders/{order_id}/status",
        json={"status": "Sent"}
    )

    assert first.status_code == 200
    assert second.status_code == 400


def test_cancel_order_twice(inventory):

    app, client, ids = inventory

    login(client)

    created = client.post(
        "/orders",
        json=order_data(ids)
    )

    assert created.status_code == 201

    order_id = created.get_json()["id"]

    first = client.put(
        f"/orders/{order_id}/status",
        json={"status": "Cancelled"}
    )

    second = client.put(
        f"/orders/{order_id}/status",
        json={"status": "Cancelled"}
    )

    assert first.status_code == 200
    assert second.status_code == 400


def test_order_total_and_status_search(inventory):

    app, client, ids = inventory

    with app.app_context():

        order = OrderService.createOrder(
            order_data(ids),
            ids["user_id"]
        )

        assert OrderService.getOrderTotal(
            order.order_id
        ) == Decimal("40.00")

        assert len(
            OrderRepository.findByStatus("Draft")
        ) == 1


# -----------------------------------------
# Stock movement validation
# -----------------------------------------

def test_sale_missing_product(inventory):

    app, client, ids = inventory

    login(client)

    response = client.post("/stock/out", json={
        "product_id": 99999,
        "quantity": 1
    })

    assert response.status_code == 404


def test_stock_unknown_user(inventory):

    app, client, ids = inventory

    with app.app_context():

        with pytest.raises(LookupError):

            StockService.recordDelivery(
                ids["product_id"],
                5,
                99999
            )

        assert StockService.getMovements() == []


def test_invalid_movement_type(inventory):

    app, client, ids = inventory

    with app.app_context():

        with pytest.raises(ValueError):

            StockService._recordMovement(
                ids["product_id"],
                5,
                ids["user_id"],
                "INVALID"
            )

        assert StockService.getMovements() == []


def test_missing_product_movement_history(inventory):

    app, client, ids = inventory

    with app.app_context():

        with pytest.raises(LookupError):

            StockService.getMovements(99999)


def test_find_stock_movement_by_id(inventory):

    app, client, ids = inventory

    with app.app_context():

        StockService.recordDelivery(
            ids["product_id"],
            5,
            ids["user_id"]
        )

        movements = StockService.getMovements(
            ids["product_id"]
        )

        assert len(movements) == 1

        found = StockMovementRepository.findById(
            movements[0].movement_id
        )

        assert found.quantity == 5
        assert found.type == "IN"


# -----------------------------------------
# Authentication validation
# -----------------------------------------

@pytest.mark.parametrize(
    "email, password",
    [
        (None, "Admin123!"),
        ("admin@example.com", None),
        ("", "Admin123!"),
        ("admin@example.com", "")
    ]
)
def test_invalid_auth_service_input(email, password):

    assert AuthService.login(email, password) is None


# -----------------------------------------
# User repository and transactions
# -----------------------------------------

def test_user_repository_save(inventory):

    app, client, ids = inventory

    with app.app_context():

        user = User(
            name="Additional Staff",
            email="additional@example.com",
            role="staff"
        )

        user.set_password("Staff123!")

        UserRepository.save(user)

        Transaction.commit()

        found = UserRepository.findByEmail(
            "additional@example.com"
        )

        assert found is not None
        assert found.role == "staff"

        assert len(UserRepository.findAll()) == 2


def test_explicit_transaction_rollback(inventory):

    app, client, ids = inventory

    with app.app_context():

        user = User(
            name="Temporary Staff",
            email="temporary@example.com",
            role="staff"
        )

        user.set_password("Staff123!")

        UserRepository.save(user)

        Transaction.rollback()

        assert UserRepository.findByEmail(
            "temporary@example.com"
        ) is None


def test_product_low_stock_property(inventory):

    app, client, ids = inventory

    with app.app_context():

        water = ProductService.getProductById(
            ids["product_id"]
        )

        coffee = ProductService.getProductById(
            ids["other_product_id"]
        )

        assert water.low_stock is False
        assert coffee.low_stock is True
