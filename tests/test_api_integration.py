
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

        supplier = Supplier(
            name="Test Supplier",
            email="supplier@example.com"
        )

        db.session.add_all([
            admin, staff, category, supplier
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
            "product_id": product.product_id,
            "category_id": category.category_id,
            "supplier_id": supplier.supplier_id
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


def product_data(ids):

    return {
        "name": "Orange Juice",
        "sku": "TEST002",
        "category_id": ids["category_id"],
        "supplier_id": ids["supplier_id"],
        "unit_price": 25,
        "quantity": 10,
        "reorder_level": 5
    }


@pytest.mark.parametrize("role", ["admin", "staff"])
def test_product_list(inventory, role):

    client, ids = inventory

    login(client, role)

    response = client.get("/products")

    assert response.status_code == 200
    assert len(response.get_json()) == 1
    assert response.get_json()[0]["name"] == "Water"


def test_product_search(inventory):

    client, ids = inventory

    login(client, "staff")

    response = client.get("/products?search=water")

    assert response.status_code == 200
    assert len(response.get_json()) == 1

    response = client.get("/products?search=unknown")

    assert response.status_code == 200
    assert response.get_json() == []


def test_product_crud(inventory):

    client, ids = inventory

    login(client, "admin")

    created = client.post(
        "/products",
        json=product_data(ids)
    )

    assert created.status_code == 201

    product_id = created.get_json()["id"]

    updated = client.put(
        f"/products/{product_id}",
        json={"name": "Updated Juice"}
    )

    assert updated.status_code == 200
    assert updated.get_json()["name"] == "Updated Juice"

    deleted = client.delete(
        f"/products/{product_id}"
    )

    assert deleted.status_code == 200

    assert len(client.get("/products").get_json()) == 1


def test_duplicate_sku(inventory):

    client, ids = inventory

    login(client, "admin")

    data = product_data(ids)
    data["sku"] = "TEST001"

    response = client.post("/products", json=data)

    assert response.status_code == 400
    assert len(client.get("/products").get_json()) == 1


def test_direct_stock_update_rejected(inventory):

    client, ids = inventory

    login(client, "admin")

    product_id = ids["product_id"]

    response = client.put(
        f"/products/{product_id}",
        json={"quantity": 999}
    )

    assert response.status_code == 400

    products = client.get("/products").get_json()

    assert products[0]["quantity"] == 10


def test_missing_product(inventory):

    client, ids = inventory

    login(client, "admin")

    response = client.put(
        "/products/99999",
        json={"name": "Unknown"}
    )

    assert response.status_code == 404


@pytest.mark.parametrize(
    "method, endpoint",
    [
        ("POST", "/products"),
        ("PUT", "/products/1"),
        ("DELETE", "/products/1"),
        ("POST", "/categories"),
        ("POST", "/suppliers")
    ]
)
def test_staff_write_denied(
    inventory, method, endpoint
):

    client, ids = inventory

    login(client, "staff")

    response = client.open(
        endpoint,
        method=method,
        json={}
    )

    assert response.status_code == 403


@pytest.mark.parametrize(
    "endpoint",
    [
        "/products",
        "/categories",
        "/suppliers"
    ]
)
def test_guest_access_denied(inventory, endpoint):

    client, ids = inventory

    response = client.get(endpoint)

    assert response.status_code == 401


@pytest.mark.parametrize("role", ["admin", "staff"])
def test_catalog_access(inventory, role):

    client, ids = inventory

    login(client, role)

    categories = client.get("/categories")
    suppliers = client.get("/suppliers")

    assert categories.status_code == 200
    assert suppliers.status_code == 200

    assert len(categories.get_json()) == 1
    assert len(suppliers.get_json()) == 1


def test_create_category(inventory):

    client, ids = inventory

    login(client, "admin")

    response = client.post("/categories", json={
        "name": "Bakery"
    })

    assert response.status_code == 201
    assert response.get_json()["name"] == "Bakery"

    assert len(client.get("/categories").get_json()) == 2


def test_duplicate_category(inventory):

    client, ids = inventory

    login(client, "admin")

    response = client.post("/categories", json={
        "name": "Beverages"
    })

    assert response.status_code == 400


def test_invalid_category(inventory):

    client, ids = inventory

    login(client, "admin")

    response = client.post("/categories", json={
        "name": ""
    })

    assert response.status_code == 400


def test_create_supplier(inventory):

    client, ids = inventory

    login(client, "admin")

    response = client.post("/suppliers", json={
        "name": "New Supplier",
        "email": "new@example.com",
        "phone": "5550100"
    })

    assert response.status_code == 201

    assert response.get_json()["name"] == "New Supplier"

    assert len(client.get("/suppliers").get_json()) == 2


def test_optional_supplier_fields(inventory):

    client, ids = inventory

    login(client, "admin")

    response = client.post("/suppliers", json={
        "name": "Simple Supplier"
    })

    assert response.status_code == 201
    assert response.get_json()["email"] is None
    assert response.get_json()["phone"] is None


def test_invalid_supplier(inventory):

    client, ids = inventory

    login(client, "admin")

    response = client.post("/suppliers", json={
        "name": ""
    })

    assert response.status_code == 400


def test_delete_product_with_history_rejected(inventory):

    client, ids = inventory

    login(client, "admin")

    product_id = ids["product_id"]

    sale = client.post("/stock/out", json={
        "product_id": product_id,
        "quantity": 1
    })

    assert sale.status_code == 200

    response = client.delete(
        f"/products/{product_id}"
    )

    assert response.status_code == 400

    assert len(client.get("/products").get_json()) == 1


def test_complete_inventory_workflow(inventory):

    client, ids = inventory

    product_id = ids["product_id"]

    # 1. Staff logs in
    login(client, "staff")

    # 2. Staff records a sale
    sale = client.post("/stock/out", json={
        "product_id": product_id,
        "quantity": 6
    })

    assert sale.status_code == 200
    assert sale.get_json()["new_quantity"] == 4
    assert sale.get_json()["low_stock"] is True

    # 3. Low-stock alert appears
    alerts = client.get("/alerts/low-stock").get_json()

    assert len(alerts) == 1
    assert alerts[0]["id"] == product_id

    # 4. Staff cannot access purchase orders
    assert client.get("/orders").status_code == 403

    # 5. Staff logs out
    assert client.post("/logout").status_code == 200

    # 6. Administrator logs in
    login(client, "admin")

    # 7. Administrator creates purchase order
    created = client.post("/orders", json={
        "supplier_id": ids["supplier_id"],
        "items": [
            {
                "product_id": product_id,
                "quantity": 10,
                "unit_cost": 8
            }
        ]
    })

    assert created.status_code == 201

    order = created.get_json()

    assert order["status"] == "Draft"

    order_id = order["id"]

    # 8. Administrator sends the order
    sent = client.put(
        f"/orders/{order_id}/status",
        json={"status": "Sent"}
    )

    assert sent.status_code == 200
    assert sent.get_json()["status"] == "Sent"

    # 9. Administrator receives the order
    received = client.post(
        f"/orders/{order_id}/receive"
    )

    assert received.status_code == 200
    assert received.get_json()["status"] == "Received"

    # 10. Inventory is replenished
    products = client.get("/products").get_json()

    assert products[0]["quantity"] == 14

    # 11. Low-stock alert disappears
    assert client.get(
        "/alerts/low-stock"
    ).get_json() == []

    # 12. Administrator verifies the report
    response = client.get("/reports/stock")

    assert response.status_code == 200

    report = response.get_json()

    assert report["total_products"] == 1
    assert report["total_units"] == 14
    assert report["inventory_value"] == 140.0

    assert report["total_stock_in"] == 10
    assert report["total_stock_out"] == 6
    assert report["total_movements"] == 2

    assert report["total_orders"] == 1
    assert report["order_summary"]["Received"] == 1

    assert report["low_stock_count"] == 0

    # 13. Administrator logs out
    assert client.post("/logout").status_code == 200

    # 14. Protected report becomes inaccessible
    assert client.get("/reports/stock").status_code == 401
