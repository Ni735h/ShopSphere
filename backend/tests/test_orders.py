
from tests.test_cart import register_and_login, create_product
from tests.test_products import create_admin_and_get_token


def test_customer_checkout(client):
    token = register_and_login(
        client,
        "checkout1@example.com"
    )

    product_id = create_product(client)

    headers = {"Authorization": f"Bearer {token}"}

    client.post(
        "/cart/items",
        headers=headers,
        json={
            "product_id": product_id,
            "quantity": 2
        }
    )

    response = client.post(
        "/orders/checkout",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["status"] == "pending"
    assert response.json()["total_amount"] == "100000.00"


def test_checkout_clears_cart(client):
    token = register_and_login(
        client,
        "checkout2@example.com"
    )

    product_id = create_product(client)

    headers = {"Authorization": f"Bearer {token}"}

    client.post(
        "/cart/items",
        headers=headers,
        json={"product_id": product_id, "quantity": 1}
    )

    client.post(
        "/orders/checkout",
        headers=headers
    )

    response = client.get(
        "/cart/",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["total_items"] == 0


def test_checkout_deducts_stock(client):
    token = register_and_login(
        client,
        "checkout3@example.com"
    )

    product_id = create_product(client)

    headers = {"Authorization": f"Bearer {token}"}

    client.post(
        "/cart/items",
        headers=headers,
        json={"product_id": product_id, "quantity": 3}
    )

    client.post(
        "/orders/checkout",
        headers=headers
    )

    from tests.conftest import TestingSessionLocal
    from app.models.product import Product

    db = TestingSessionLocal()

    product = db.query(Product).filter(
        Product.id == product_id
    ).first()

    assert product.stock == 7

    db.close()


def test_customer_can_view_own_orders(client):
    token = register_and_login(
        client,
        "checkout4@example.com"
    )

    product_id = create_product(client)

    headers = {"Authorization": f"Bearer {token}"}

    client.post(
        "/cart/items",
        headers=headers,
        json={"product_id": product_id, "quantity": 1}
    )

    client.post(
        "/orders/checkout",
        headers=headers
    )

    response = client.get(
        "/orders/my-orders",
        headers=headers
    )

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_customer_cannot_view_another_orders(client):
    token1 = register_and_login(
        client,
        "checkout5@example.com"
    )

    token2 = register_and_login(
        client,
        "checkout6@example.com"
    )

    product_id = create_product(client)

    headers1 = {"Authorization": f"Bearer {token1}"}
    headers2 = {"Authorization": f"Bearer {token2}"}

    client.post(
        "/cart/items",
        headers=headers1,
        json={"product_id": product_id, "quantity": 1}
    )

    client.post(
        "/orders/checkout",
        headers=headers1
    )

    response = client.get(
        "/orders/my-orders",
        headers=headers2
    )

    assert response.status_code == 200
    assert response.json() == []


def test_admin_can_cancel_order_and_restore_stock(client):
    customer_token = register_and_login(
        client,
        "checkout7@example.com"
    )

    admin_token = create_admin_and_get_token(client)

    product_id = create_product(client)

    customer_headers = {
        "Authorization": f"Bearer {customer_token}"
    }

    admin_headers = {
        "Authorization": f"Bearer {admin_token}"
    }

    client.post(
        "/cart/items",
        headers=customer_headers,
        json={"product_id": product_id, "quantity": 2}
    )

    checkout_response = client.post(
        "/orders/checkout",
        headers=customer_headers
    )

    order_id = checkout_response.json()["id"]

    response = client.patch(
        f"/orders/{order_id}/status",
        headers=admin_headers,
        json={"status": "cancelled"}
    )

    assert response.status_code == 200
    assert response.json()["status"] == "cancelled"

    from tests.conftest import TestingSessionLocal
    from app.models.product import Product

    db = TestingSessionLocal()

    product = db.query(Product).filter(
        Product.id == product_id
    ).first()

    assert product.stock == 10

    db.close()
