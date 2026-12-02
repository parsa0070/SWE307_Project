
import pytest

from app import create_app
from app.extensions import db
from app.models import User, Category, Supplier, Product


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

        water_id = water.product_id
        coffee_id = coffee.product_id
        supplier_id = supplier.supplier_id

    yield (
        app,
        app.test_client(),
        water_id,
        coffee_id,
        supplier_id
    )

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


def test_admin_report_access(inventory):

    app, client, water_id, coffee_id, supplier_id = inventory

    login(client, "admin")

    response = client.get("/reports/stock")

    assert response.status_code == 200


def test_staff_report_denied(inventory):

    app, client, water_id, coffee_id, supplier_id = inventory

    login(client, "staff")

    response = client.get("/reports/stock")

    assert response.status_code == 403


def test_guest_report_denied(inventory):

    app, client, water_id, coffee_id, supplier_id = inventory

    response = client.get("/reports/stock")

    assert response.status_code == 401


def test_inventory_totals(inventory):

    app, client, water_id, coffee_id, supplier_id = inventory

    login(client, "admin")

    report = client.get("/reports/stock").get_json()

    assert report["total_products"] == 2
    assert report["total_units"] == 13
    assert report["inventory_value"] == 400.0


def test_low_stock_report(inventory):

    app, client, water_id, coffee_id, supplier_id = inventory

    login(client, "admin")

    report = client.get("/reports/stock").get_json()

    assert report["low_stock_count"] == 1
    assert report["out_of_stock_count"] == 0

    assert len(report["low_stock_products"]) == 1

    assert report["low_stock_products"][0]["id"] == coffee_id


def test_empty_movement_and_order_summary(inventory):

    app, client, water_id, coffee_id, supplier_id = inventory

    login(client, "admin")

    report = client.get("/reports/stock").get_json()

    assert report["total_movements"] == 0
    assert report["total_stock_in"] == 0
    assert report["total_stock_out"] == 0
    assert report["total_orders"] == 0

    assert report["order_summary"] == {
        "Draft": 0,
        "Sent": 0,
        "Received": 0,
        "Cancelled": 0
    }


def test_report_after_stock_changes(inventory):

    app, client, water_id, coffee_id, supplier_id = inventory

    login(client, "admin")

    delivery = client.post("/stock/in", json={
        "product_id": water_id,
        "quantity": 5
    })

    assert delivery.status_code == 200

    sale = client.post("/stock/out", json={
        "product_id": coffee_id,
        "quantity": 3
    })

    assert sale.status_code == 200

    report = client.get("/reports/stock").get_json()

    assert report["total_units"] == 15
    assert report["inventory_value"] == 150.0
    assert report["total_movements"] == 2
    assert report["total_stock_in"] == 5
    assert report["total_stock_out"] == 3
    assert report["out_of_stock_count"] == 1


def test_report_after_order_reception(inventory):

    app, client, water_id, coffee_id, supplier_id = inventory

    login(client, "admin")

    response = client.post("/orders", json={
        "supplier_id": supplier_id,
        "items": [
            {
                "product_id": water_id,
                "quantity": 5,
                "unit_cost": 8
            }
        ]
    })

    assert response.status_code == 201

    order_id = response.get_json()["id"]

    report = client.get("/reports/stock").get_json()

    assert report["order_summary"]["Draft"] == 1

    sent = client.put(
        f"/orders/{order_id}/status",
        json={"status": "Sent"}
    )

    assert sent.status_code == 200

    report = client.get("/reports/stock").get_json()

    assert report["order_summary"]["Sent"] == 1
    assert report["order_summary"]["Draft"] == 0

    received = client.post(
        f"/orders/{order_id}/receive"
    )

    assert received.status_code == 200

    report = client.get("/reports/stock").get_json()

    assert report["total_orders"] == 1
    assert report["order_summary"]["Received"] == 1
    assert report["order_summary"]["Sent"] == 0
    assert report["total_units"] == 18
    assert report["inventory_value"] == 450.0
    assert report["total_stock_in"] == 5
    assert report["total_movements"] == 1
    assert report["orders"][0]["status"] == "Received"
