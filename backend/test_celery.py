
from app.tasks.order_tasks import send_order_confirmation

result = send_order_confirmation.delay(
    101,
    "customer@example.com"
)

print("Task submitted successfully!")
print("Task ID:", result.id)
