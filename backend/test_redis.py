
from app.database.redis import (
    redis_client,
    check_redis_connection
)

if check_redis_connection():
    print("Redis connected successfully!")

    redis_client.set("project", "ShopSphere")

    result = redis_client.get("project")

    print("Redis stored value:", result)

else:
    print("Redis connection failed!")
