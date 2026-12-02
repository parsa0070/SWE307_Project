
import pytest

from app import create_app
from app.extensions import db

from app.models import (
    User,
    Category,
    Supplier,
    Product
)

from app.services import StockService
from app.repositories import ProductRepository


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

        staff = User(
            name="Test Staff",
            email="staff@example.com",
            role="staff"
        )

        staff.set_password("Staff123!")

        category = Category(name="Beverages")

        supplier = Supplier(name="Test Supplier")

        db.session.add_all([
            admin, staff, category, supplier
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

        order_data = {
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

        admin_id = admin.user_id

    yield app, app.test_client(), order_data, admin_id

    with app.app_context():

        db.session.remove()
        db.drop_all()


def login(client, role):

    password = (
        "Admin123!" if role == "admin"
        else "Staff123!"
    )

    response = client.post("/login", json={
        "email": f"{role}@example.com",
        "password": password
    })

    assert response.status_code == 200


def create_order(client, data):

    response = client.post("/orders", json=data)

    assert response.status_code == 201

    return response.get_json()["id"]


def test_create_order(inventory):

    app, client, data, admin_id = inventory

    login(client, "admin")

    response = client.post("/orders", json=data)

    assert response.status_code == 201

    order = response.get_json()

    assert order["status"] == "Draft"
    assert order["created_by"] == admin_id
    assert len(order["items"]) == 2
    assert order["total"] == 740.0

    with app.app_context():

        water = ProductRepository.findById(
            data["items"][0]["product_id"]
        )

        assert water.quantity == 10
        assert StockService.getMovements() == []


def test_list_orders(inventory):

    app, client, data, admin_id = inventory

    login(client, "admin")

    order_id = create_order(client, data)

    response = client.get("/orders")

    assert response.status_code == 200
    assert len(response.get_json()) == 1
    assert response.get_json()[0]["id"] == order_id


def test_send_order(inventory):

    app, client, data, admin_id = inventory

    login(client, "admin")

    order_id = create_order(client, data)

    response = client.put(
        f"/orders/{order_id}/status",
        json={"status": "Sent"}
    )

    assert response.status_code == 200
    assert response.get_json()["status"] == "Sent"


def test_receive_order(inventory):

    app, client, data, admin_id = inventory

    login(client, "admin")

    order_id = create_order(client, data)

    sent = client.put(
        f"/orders/{order_id}/status",
        json={"status": "Sent"}
    )

    assert sent.status_code == 200

    response = client.post(
        f"/orders/{order_id}/receive"
    )

    assert response.status_code == 200
    assert response.get_json()["status"] == "Received"
    assert response.get_json()["received_at"] is not None

    with app.app_context():

        water = ProductRepository.findById(
            data["items"][0]["product_id"]
        )

        coffee = ProductRepository.findById(
            data["items"][1]["product_id"]
        )

        assert water.quantity == 15
        assert coffee.quantity == 13

        movements = StockService.getMovements()

        assert len(movements) == 2

        assert all(
            movement.type == "IN"
            for movement in movements
        )

        assert all(
            movement.user_id == admin_id
            for movement in movements
        )


def test_cancel_order(inventory):

    app, client, data, admin_id = inventory

    login(client, "admin")

    order_id = create_order(client, data)

    response = client.put(
        f"/orders/{order_id}/status",
        json={"status": "Cancelled"}
    )

    assert response.status_code == 200

    assert response.get_json()["status"] == "Cancelled"

    response = client.post(
        f"/orders/{order_id}/receive"
    )

    assert response.status_code == 400

    with app.app_context():

        assert StockService.getMovements() == []


def test_receive_draft_rejected(inventory):

    app, client, data, admin_id = inventory

    login(client, "admin")

    order_id = create_order(client, data)

    response = client.post(
        f"/orders/{order_id}/receive"
    )

    assert response.status_code == 400

    assert client.get("/orders").get_json()[0][
        "status"
    ] == "Draft"

    with app.app_context():

        assert StockService.getMovements() == []


def test_duplicate_reception_rejected(inventory):

    app, client, data, admin_id = inventory

    login(client, "admin")

    order_id = create_order(client, data)

    response = client.put(
        f"/orders/{order_id}/status",
        json={"status": "Sent"}
    )

    assert response.status_code == 200

    first = client.post(
        f"/orders/{order_id}/receive"
    )

    second = client.post(
        f"/orders/{order_id}/receive"
    )

    assert first.status_code == 200
    assert second.status_code == 400

    with app.app_context():

        water = ProductRepository.findById(
            data["items"][0]["product_id"]
        )

        assert water.quantity == 15
        assert len(StockService.getMovements()) == 2


def test_invalid_status_rejected(inventory):

    app, client, data, admin_id = inventory

    login(client, "admin")

    order_id = create_order(client, data)

    response = client.put(
        f"/orders/{order_id}/status",
        json={"status": "Received"}
    )

    assert response.status_code == 400


def test_empty_order_rejected(inventory):

    app, client, data, admin_id = inventory

    login(client, "admin")

    data["items"] = []

    response = client.post("/orders", json=data)

    assert response.status_code == 400
    assert client.get("/orders").get_json() == []


def test_missing_order(inventory):

    app, client, data, admin_id = inventory

    login(client, "admin")

    response = client.post(
        "/orders/99999/receive"
    )

    assert response.status_code == 404


@pytest.mark.parametrize(
    "method, endpoint",
    [
        ("GET", "/orders"),
        ("POST", "/orders"),
        ("PUT", "/orders/1/status"),
        ("POST", "/orders/1/receive")
    ]
)
def test_staff_access_denied(
    inventory, method, endpoint
):

    app, client, data, admin_id = inventory

    login(client, "staff")

    response = client.open(
        endpoint,
        method=method,
        json=data
    )

    assert response.status_code == 403


@pytest.mark.parametrize(
    "method, endpoint",
    [
        ("GET", "/orders"),
        ("POST", "/orders"),
        ("PUT", "/orders/1/status"),
        ("POST", "/orders/1/receive")
    ]
)
def test_guest_access_denied(
    inventory, method, endpoint
):

    app, client, data, admin_id = inventory

    response = client.open(
        endpoint,
        method=method,
        json=data
    )

    assert response.status_code == 401


def test_creator_identity(inventory):

    app, client, data, admin_id = inventory

    login(client, "admin")

    data["created_by"] = 99999

    response = client.post("/orders", json=data)

    assert response.status_code == 201

    assert response.get_json()[
        "created_by"
    ] == admin_id
