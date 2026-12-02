
import pytest

from app import create_app
from app.extensions import db
from app.models import User
from app.auth import admin_required, staff_required


class TestConfig:
    TESTING = True
    SECRET_KEY = "testing-only"
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    SQLALCHEMY_TRACK_MODIFICATIONS = False


@pytest.fixture
def client():

    app = create_app(TestConfig)

    # Temporary endpoints for permission testing
    @app.route("/test-admin")
    @admin_required
    def test_admin_route():

        return {"message": "Admin access granted."}, 200

    @app.route("/test-staff")
    @staff_required
    def test_staff_route():

        return {"message": "Shared access granted."}, 200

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

        db.session.add_all([admin, staff])
        db.session.commit()

    yield app.test_client()

    with app.app_context():

        db.session.remove()
        db.drop_all()


def login_admin(client):

    return client.post("/login", json={
        "email": "admin@example.com",
        "password": "Admin123!"
    })


def login_staff(client):

    return client.post("/login", json={
        "email": "staff@example.com",
        "password": "Staff123!"
    })


def test_admin_login(client):

    response = login_admin(client)

    assert response.status_code == 200
    assert response.get_json()["user"]["role"] == "admin"
    assert response.headers.get("Set-Cookie") is not None


def test_staff_login(client):

    response = login_staff(client)

    assert response.status_code == 200
    assert response.get_json()["user"]["role"] == "staff"


def test_wrong_password(client):

    response = client.post("/login", json={
        "email": "admin@example.com",
        "password": "WrongPassword"
    })

    assert response.status_code == 401


def test_unknown_user(client):

    response = client.post("/login", json={
        "email": "unknown@example.com",
        "password": "Test123!"
    })

    assert response.status_code == 401


def test_missing_credentials(client):

    response = client.post("/login", json={})

    assert response.status_code == 400


def test_invalid_request(client):

    response = client.post("/login", json=[])

    assert response.status_code == 400


def test_authenticated_user(client):

    login_admin(client)

    response = client.get("/me")

    assert response.status_code == 200

    data = response.get_json()

    assert data["name"] == "Test Admin"
    assert data["role"] == "admin"
    assert "id" in data
    assert "password" not in data
    assert "password_hash" not in data


def test_unauthenticated_user(client):

    response = client.get("/me")

    assert response.status_code == 401


def test_logout(client):

    login_admin(client)

    assert client.get("/me").status_code == 200

    response = client.post("/logout")

    assert response.status_code == 200
    assert client.get("/me").status_code == 401


def test_unauthenticated_logout(client):

    response = client.post("/logout")

    assert response.status_code == 401


def test_admin_access(client):

    login_admin(client)

    response = client.get("/test-admin")

    assert response.status_code == 200


def test_staff_admin_access_denied(client):

    login_staff(client)

    response = client.get("/test-admin")

    assert response.status_code == 403

    assert response.get_json()["error"] == (
        "Permission denied."
    )


def test_staff_shared_access(client):

    login_staff(client)

    response = client.get("/test-staff")

    assert response.status_code == 200


def test_admin_shared_access(client):

    login_admin(client)

    response = client.get("/test-staff")

    assert response.status_code == 200


def test_guest_admin_access_denied(client):

    response = client.get("/test-admin")

    assert response.status_code == 401


def test_guest_shared_access_denied(client):

    response = client.get("/test-staff")

    assert response.status_code == 401


def test_failed_login_does_not_authenticate(client):

    response = client.post("/login", json={
        "email": "admin@example.com",
        "password": "IncorrectPassword"
    })

    assert response.status_code == 401
    assert client.get("/me").status_code == 401
