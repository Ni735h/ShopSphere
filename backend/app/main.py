
from fastapi import FastAPI

from app.models.user import User
from app.models.product import Product
from app.models.cart import CartItem
from app.models.order import Order, OrderItem

from app.routes.auth import router as auth_router
from app.routes.admin import router as admin_router
from app.routes.products import router as products_router
from app.routes.cart import router as cart_router
from app.routes.orders import router as orders_router

app = FastAPI(
    title="ShopSphere API",
    description="E-Commerce Backend System",
    version="1.0.0"
)

app.include_router(auth_router)
app.include_router(admin_router)
app.include_router(products_router)
app.include_router(cart_router)
app.include_router(orders_router)


@app.get("/")
def home():
    return {"message": "ShopSphere API is running"}


@app.get("/health")
def health_check():
    return {"status": "Healthy"}
