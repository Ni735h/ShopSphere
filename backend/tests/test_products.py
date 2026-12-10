
def create_admin_and_get_token(client):
    # Register a test admin
    client.post(
        "/auth/register",
        json={
            "name": "Test Admin",
            "email": "admin_test@example.com",
            "password": "AdminPassword123"
        }
    )

    # Promote test user to admin in the test database
    from app.database.connection import get_db
    from app.models.user import User
    from tests.conftest import TestingSessionLocal

    db = TestingSessionLocal()

    admin = db.query(User).filter(
        User.email == "admin_test@example.com"
    ).first()

    admin.role = "admin"
    db.commit()
    db.close()

    # Login and get token
    response = client.post(
        "/auth/login",
        data={
            "username": "admin_test@example.com",
            "password": "AdminPassword123"
        }
    )

    return response.json()["access_token"]


def test_public_product_listing(client):
    response = client.get("/products/")

    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_create_product_without_token(client):
    response = client.post(
        "/products/",
        json={
            "name": "Test Laptop",
            "description": "Testing laptop",
            "price": 50000,
            "stock": 10,
            "category": "Electronics"
        }
    )

    assert response.status_code == 401


def test_admin_can_create_product(client):
    token = create_admin_and_get_token(client)

    response = client.post(
        "/products/",
        headers={
            "Authorization": f"Bearer {token}"
        },
        json={
            "name": "Test Laptop",
            "description": "Testing laptop",
            "price": 50000,
            "stock": 10,
            "category": "Electronics"
        }
    )

    assert response.status_code == 201
    assert response.json()["name"] == "Test Laptop"
    assert response.json()["stock"] == 10


def test_get_single_product(client):
    token = create_admin_and_get_token(client)

    create_response = client.post(
        "/products/",
        headers={
            "Authorization": f"Bearer {token}"
        },
        json={
            "name": "Test Mouse",
            "description": "Wireless mouse",
            "price": 800,
            "stock": 20,
            "category": "Accessories"
        }
    )

    product_id = create_response.json()["id"]

    response = client.get(f"/products/{product_id}")

    assert response.status_code == 200
    assert response.json()["name"] == "Test Mouse"
