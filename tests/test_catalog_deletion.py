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

        unused_category = Category(name="Unused Category")
        unused_supplier = Supplier(name="Unused Supplier")

        db.session.add_all([
            admin,
            staff,
            category,
            supplier,
            unused_category,
            unused_supplier
        ])

        db.session.flush()

        product = Product(
            name="Water",
            sku="TEST001",
            category_id=category.category_id,
            supplier_id=supplier.supplier_id,
            unit_price=10,
            quantity=10,
            reorder_level=5
        )

        db.session.add(product)
        db.session.commit()

        ids = {
            "product": product.product_id,
            "category": category.category_id,
            "supplier": supplier.supplier_id,
            "unused_category": unused_category.category_id,
            "unused_supplier": unused_supplier.supplier_id
        }

    yield app.test_client(), ids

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


def test_delete_unused_supplier(inventory):

    client, ids = inventory
    login(client, "admin")

    response = client.delete(
        f"/suppliers/{ids['unused_supplier']}"
    )

    assert response.status_code == 200

    suppliers = client.get("/suppliers").get_json()

    assert len(suppliers) == 1
    assert suppliers[0]["id"] == ids["supplier"]


def test_delete_unused_category(inventory):

    client, ids = inventory
    login(client, "admin")

    response = client.delete(
        f"/categories/{ids['unused_category']}"
    )

    assert response.status_code == 200

    categories = client.get("/categories").get_json()

    assert len(categories) == 1
    assert categories[0]["id"] == ids["category"]


def test_delete_supplier_with_products_rejected(inventory):

    client, ids = inventory
    login(client, "admin")

    response = client.delete(
        f"/suppliers/{ids['supplier']}"
    )

    assert response.status_code == 400
    assert "products" in response.get_json()["error"]

    assert len(client.get("/suppliers").get_json()) == 2
    assert len(client.get("/products").get_json()) == 1


def test_delete_category_with_products_rejected(inventory):

    client, ids = inventory
    login(client, "admin")

    response = client.delete(
        f"/categories/{ids['category']}"
    )

    assert response.status_code == 400
    assert "products" in response.get_json()["error"]

    assert len(client.get("/categories").get_json()) == 2
    assert len(client.get("/products").get_json()) == 1


def test_delete_supplier_with_order_history_rejected(inventory):

    client, ids = inventory
    login(client, "admin")

    created = client.post("/orders", json={
        "supplier_id": ids["supplier"],
        "items": [
            {
                "product_id": ids["product"],
                "quantity": 5,
                "unit_cost": 8
            }
        ]
    })

    assert created.status_code == 201

    order_id = created.get_json()["id"]

    cancelled = client.put(
        f"/orders/{order_id}/status",
        json={"status": "Cancelled"}
    )

    assert cancelled.status_code == 200

    # Move the product to another supplier to isolate
    # the purchase order history dependency.

    updated = client.put(
        f"/products/{ids['product']}",
        json={
            "supplier_id": ids["unused_supplier"]
        }
    )

    assert updated.status_code == 200

    response = client.delete(
        f"/suppliers/{ids['supplier']}"
    )

    assert response.status_code == 400
    assert "purchase order history" in response.get_json()["error"]

    assert len(client.get("/suppliers").get_json()) == 2
    assert len(client.get("/orders").get_json()) == 1


def test_delete_missing_supplier(inventory):

    client, ids = inventory
    login(client, "admin")

    response = client.delete("/suppliers/99999")

    assert response.status_code == 404
    assert len(client.get("/suppliers").get_json()) == 2


def test_delete_missing_category(inventory):

    client, ids = inventory
    login(client, "admin")

    response = client.delete("/categories/99999")

    assert response.status_code == 404
    assert len(client.get("/categories").get_json()) == 2


def test_staff_supplier_deletion_denied(inventory):

    client, ids = inventory
    login(client, "staff")

    response = client.delete(
        f"/suppliers/{ids['unused_supplier']}"
    )

    assert response.status_code == 403
    assert len(client.get("/suppliers").get_json()) == 2


def test_staff_category_deletion_denied(inventory):

    client, ids = inventory
    login(client, "staff")

    response = client.delete(
        f"/categories/{ids['unused_category']}"
    )

    assert response.status_code == 403
    assert len(client.get("/categories").get_json()) == 2


def test_guest_supplier_deletion_denied(inventory):

    client, ids = inventory

    response = client.delete(
        f"/suppliers/{ids['unused_supplier']}"
    )

    assert response.status_code == 401

    login(client, "admin")
    assert len(client.get("/suppliers").get_json()) == 2


def test_guest_category_deletion_denied(inventory):

    client, ids = inventory

    response = client.delete(
        f"/categories/{ids['unused_category']}"
    )

    assert response.status_code == 401

    login(client, "admin")
    assert len(client.get("/categories").get_json()) == 2
