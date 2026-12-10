
def register_and_login(client, email):
    client.post(
        "/auth/register",
        json={
            "name": "Cart Test User",
            "email": email,
            "password": "TestPassword123"
        }
    )

    response = client.post(
        "/auth/login",
        data={
            "username": email,
            "password": "TestPassword123"
        }
    )

    return response.json()["access_token"]


def create_product(client):
    from tests.conftest import TestingSessionLocal
    from app.models.product import Product

    db = TestingSessionLocal()

    product = Product(
        name="Cart Test Laptop",
        description="Laptop for cart testing",
        price=50000,
        stock=10,
        category="Electronics"
    )

    db.add(product)
    db.commit()
    db.refresh(product)

    product_id = product.id
    db.close()

    return product_id


def test_add_product_to_cart(client):
    token = register_and_login(
        client,
        "cart1@example.com"
    )

    product_id = create_product(client)

    response = client.post(
        "/cart/items",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "product_id": product_id,
            "quantity": 2
        }
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Product added to cart successfully"


def test_add_same_product_twice(client):
    token = register_and_login(
        client,
        "cart2@example.com"
    )

    product_id = create_product(client)

    headers = {"Authorization": f"Bearer {token}"}

    client.post(
        "/cart/items",
        headers=headers,
        json={"product_id": product_id, "quantity": 2}
    )

    client.post(
        "/cart/items",
        headers=headers,
        json={"product_id": product_id, "quantity": 3}
    )

    response = client.get(
        "/cart/",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["total_items"] == 5
    assert response.json()["items"][0]["quantity"] == 5


def test_cart_stock_validation(client):
    token = register_and_login(
        client,
        "cart3@example.com"
    )

    product_id = create_product(client)

    response = client.post(
        "/cart/items",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "product_id": product_id,
            "quantity": 50
        }
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Requested quantity exceeds available stock"


def test_customer_cannot_access_another_cart(client):
    token1 = register_and_login(
        client,
        "customer1@example.com"
    )

    token2 = register_and_login(
        client,
        "customer2@example.com"
    )

    product_id = create_product(client)

    client.post(
        "/cart/items",
        headers={"Authorization": f"Bearer {token1}"},
        json={
            "product_id": product_id,
            "quantity": 2
        }
    )

    response = client.get(
        "/cart/",
        headers={"Authorization": f"Bearer {token2}"}
    )

    assert response.status_code == 200
    assert response.json()["total_items"] == 0


def test_update_cart_quantity(client):
    token = register_and_login(
        client,
        "cart4@example.com"
    )

    product_id = create_product(client)

    headers = {"Authorization": f"Bearer {token}"}

    client.post(
        "/cart/items",
        headers=headers,
        json={"product_id": product_id, "quantity": 2}
    )

    response = client.put(
        f"/cart/items/{product_id}",
        headers=headers,
        json={"quantity": 4}
    )

    assert response.status_code == 200

    cart = client.get("/cart/", headers=headers)

    assert cart.json()["items"][0]["quantity"] == 4


def test_remove_cart_item(client):
    token = register_and_login(
        client,
        "cart5@example.com"
    )

    product_id = create_product(client)

    headers = {"Authorization": f"Bearer {token}"}

    client.post(
        "/cart/items",
        headers=headers,
        json={"product_id": product_id, "quantity": 2}
    )

    response = client.delete(
        f"/cart/items/{product_id}",
        headers=headers
    )

    assert response.status_code == 200

    cart = client.get("/cart/", headers=headers)

    assert cart.json()["total_items"] == 0
