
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

        healthy = Product(
            name="Water",
            sku="TEST001",
            category_id=category.category_id,
            supplier_id=supplier.supplier_id,
            unit_price=10,
            quantity=10,
            reorder_level=5
        )

        low = Product(
            name="Coffee",
            sku="TEST002",
            category_id=category.category_id,
            supplier_id=supplier.supplier_id,
            unit_price=100,
            quantity=3,
            reorder_level=5
        )

        db.session.add_all([healthy, low])
        db.session.commit()

        healthy_id = healthy.product_id
        low_id = low.product_id

    yield app.test_client(), healthy_id, low_id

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


@pytest.mark.parametrize("role", ["admin", "staff"])
def test_low_stock_access(inventory, role):

    client, healthy_id, low_id = inventory

    login(client, role)

    response = client.get("/alerts/low-stock")

    assert response.status_code == 200

    products = response.get_json()

    assert len(products) == 1
    assert products[0]["id"] == low_id
    assert products[0]["low_stock"] is True


def test_unauthenticated_alerts(inventory):

    client, healthy_id, low_id = inventory

    response = client.get("/alerts/low-stock")

    assert response.status_code == 401


def test_sale_creates_alert(inventory):

    client, healthy_id, low_id = inventory

    login(client, "staff")

    response = client.post("/stock/out", json={
        "product_id": healthy_id,
        "quantity": 5
    })

    assert response.status_code == 200
    assert response.get_json()["low_stock"] is True

    alerts = client.get("/alerts/low-stock").get_json()

    alert_ids = [product["id"] for product in alerts]

    assert healthy_id in alert_ids
    assert low_id in alert_ids


def test_delivery_removes_alert(inventory):

    client, healthy_id, low_id = inventory

    login(client, "staff")

    response = client.post("/stock/in", json={
        "product_id": low_id,
        "quantity": 10
    })

    assert response.status_code == 200
    assert response.get_json()["low_stock"] is False

    alerts = client.get("/alerts/low-stock").get_json()

    assert alerts == []
