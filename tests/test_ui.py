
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


def test_public_login_page(inventory):

    client, ids = inventory

    response = client.get("/ui/login")

    assert response.status_code == 200

    assert "StockSense" in response.get_data(
        as_text=True
    )


@pytest.mark.parametrize(
    "endpoint",
    [
        "/ui/dashboard",
        "/ui/products",
        "/ui/stock",
        "/ui/alerts",
        "/ui/suppliers",
        "/ui/orders",
        "/ui/orders/new",
        "/ui/orders/1",
        "/ui/report"
    ]
)
def test_guest_redirect(inventory, endpoint):

    client, ids = inventory

    response = client.get(endpoint)

    assert response.status_code == 302
    assert response.location == "/ui/login"


@pytest.mark.parametrize(
    "endpoint",
    [
        "/ui/dashboard",
        "/ui/products",
        "/ui/stock",
        "/ui/alerts",
        "/ui/suppliers",
        "/ui/orders",
        "/ui/orders/new",
        "/ui/report"
    ]
)
def test_admin_page_access(inventory, endpoint):

    client, ids = inventory

    login(client, "admin")

    response = client.get(endpoint)

    assert response.status_code == 200
    assert response.mimetype == "text/html"


@pytest.mark.parametrize(
    "endpoint",
    [
        "/ui/dashboard",
        "/ui/products",
        "/ui/stock",
        "/ui/alerts",
        "/ui/suppliers"
    ]
)
def test_staff_page_access(inventory, endpoint):

    client, ids = inventory

    login(client, "staff")

    response = client.get(endpoint)

    assert response.status_code == 200


@pytest.mark.parametrize(
    "endpoint",
    [
        "/ui/orders",
        "/ui/orders/new",
        "/ui/orders/1",
        "/ui/report"
    ]
)
def test_staff_admin_page_denied(
    inventory, endpoint
):

    client, ids = inventory

    login(client, "staff")

    response = client.get(endpoint)

    assert response.status_code == 403
    assert response.mimetype == "text/html"


@pytest.mark.parametrize("role", ["admin", "staff"])
def test_authenticated_login_redirect(
    inventory, role
):

    client, ids = inventory

    login(client, role)

    response = client.get("/ui/login")

    assert response.status_code == 302
    assert response.location == "/ui/dashboard"


def test_missing_order_page(inventory):

    client, ids = inventory

    login(client, "admin")

    response = client.get("/ui/orders/99999")

    assert response.status_code == 404


def test_existing_order_page(inventory):

    client, ids = inventory

    login(client, "admin")

    created = client.post("/orders", json={
        "supplier_id": ids["supplier_id"],
        "items": [
            {
                "product_id": ids["product_id"],
                "quantity": 5,
                "unit_cost": 8
            }
        ]
    })

    assert created.status_code == 201

    order_id = created.get_json()["id"]

    response = client.get(
        f"/ui/orders/{order_id}"
    )

    assert response.status_code == 200

    html = response.get_data(as_text=True)

    assert f"Purchase Order #{order_id}" in html
    assert "Draft" in html


def test_logout_protects_ui(inventory):

    client, ids = inventory

    login(client, "admin")

    assert client.get(
        "/ui/dashboard"
    ).status_code == 200

    assert client.post(
        "/logout"
    ).status_code == 200

    response = client.get("/ui/dashboard")

    assert response.status_code == 302
    assert response.location == "/ui/login"


def test_staff_navigation(inventory):

    client, ids = inventory

    login(client, "staff")

    html = client.get(
        "/ui/dashboard"
    ).get_data(as_text=True)

    assert 'href="/ui/products"' in html
    assert 'href="/ui/stock"' in html

    assert 'href="/ui/orders"' not in html
    assert 'href="/ui/report"' not in html


def test_admin_navigation(inventory):

    client, ids = inventory

    login(client, "admin")

    html = client.get(
        "/ui/dashboard"
    ).get_data(as_text=True)

    assert 'href="/ui/products"' in html
    assert 'href="/ui/orders"' in html
    assert 'href="/ui/report"' in html


def test_api_authentication_unchanged(inventory):

    client, ids = inventory

    api_response = client.get("/products")

    ui_response = client.get("/ui/products")

    assert api_response.status_code == 401
    assert api_response.is_json

    assert ui_response.status_code == 302
    assert ui_response.location == "/ui/login"
