
import pytest

from app import create_app
from app.extensions import db
from app.models import User, Category, Supplier, Product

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

        product_id = product.product_id
        staff_id = staff.user_id

    yield app, app.test_client(), product_id, staff_id

    with app.app_context():

        db.session.remove()
        db.drop_all()


def login(client, role):

    credentials = {
        "admin": {
            "email": "admin@example.com",
            "password": "Admin123!"
        },
        "staff": {
            "email": "staff@example.com",
            "password": "Staff123!"
        }
    }

    response = client.post(
        "/login", json=credentials[role]
    )

    assert response.status_code == 200


@pytest.mark.parametrize("role", ["admin", "staff"])
def test_stock_in(inventory, role):

    app, client, product_id, staff_id = inventory

    login(client, role)

    response = client.post("/stock/in", json={
        "product_id": product_id,
        "quantity": 5
    })

    assert response.status_code == 200

    assert response.get_json() == {
        "new_quantity": 15,
        "low_stock": False
    }


@pytest.mark.parametrize("role", ["admin", "staff"])
def test_stock_out(inventory, role):

    app, client, product_id, staff_id = inventory

    login(client, role)

    response = client.post("/stock/out", json={
        "product_id": product_id,
        "quantity": 2
    })

    assert response.status_code == 200

    assert response.get_json() == {
        "new_quantity": 8,
        "low_stock": False
    }


def test_low_stock_response(inventory):

    app, client, product_id, staff_id = inventory

    login(client, "staff")

    response = client.post("/stock/out", json={
        "product_id": product_id,
        "quantity": 5
    })

    assert response.status_code == 200

    assert response.get_json() == {
        "new_quantity": 5,
        "low_stock": True
    }


def test_insufficient_stock(inventory):

    app, client, product_id, staff_id = inventory

    login(client, "staff")

    response = client.post("/stock/out", json={
        "product_id": product_id,
        "quantity": 20
    })

    assert response.status_code == 400

    with app.app_context():

        product = ProductRepository.findById(
            product_id
        )

        assert product.quantity == 10
        assert StockService.getMovements() == []


@pytest.mark.parametrize(
    "endpoint", ["/stock/in", "/stock/out"]
)
def test_unauthenticated_stock(inventory, endpoint):

    app, client, product_id, staff_id = inventory

    response = client.post(endpoint, json={
        "product_id": product_id,
        "quantity": 2
    })

    assert response.status_code == 401


def test_invalid_quantity(inventory):

    app, client, product_id, staff_id = inventory

    login(client, "staff")

    response = client.post("/stock/in", json={
        "product_id": product_id,
        "quantity": -5
    })

    assert response.status_code == 400


def test_missing_product(inventory):

    app, client, product_id, staff_id = inventory

    login(client, "admin")

    response = client.post("/stock/in", json={
        "product_id": 99999,
        "quantity": 5
    })

    assert response.status_code == 404


def test_movement_user_identity(inventory):

    app, client, product_id, staff_id = inventory

    login(client, "staff")

    response = client.post("/stock/in", json={
        "product_id": product_id,
        "quantity": 5,
        "user_id": 99999
    })

    assert response.status_code == 200

    with app.app_context():

        movements = StockService.getMovements()

        assert len(movements) == 1
        assert movements[0].user_id == staff_id
        assert movements[0].quantity == 5
        assert movements[0].type == "IN"
