
from app.celery_app import celery_app


@celery_app.task(name="app.tasks.order_tasks.send_order_confirmation")
def send_order_confirmation(order_id: int, customer_email: str):
    print(
        f"Sending order confirmation for Order #{order_id} "
        f"to {customer_email}"
    )

    return {
        "message": "Order confirmation task completed",
        "order_id": order_id,
        "customer_email": customer_email
    }
