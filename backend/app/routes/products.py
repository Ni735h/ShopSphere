
import json

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.database.redis import redis_client
from app.models.product import Product
from app.models.user import User
from app.schemas.product import (
    ProductCreate,
    ProductUpdate,
    ProductResponse
)
from app.services.security import get_admin_user

router = APIRouter(
    prefix="/products",
    tags=["Products"]
)

CACHE_KEY = "products:all"
CACHE_EXPIRY = 60


# Create product (Admin only)
@router.post(
    "/",
    response_model=ProductResponse,
    status_code=status.HTTP_201_CREATED
)
def create_product(
    product_data: ProductCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user)
):
    new_product = Product(
        name=product_data.name,
        description=product_data.description,
        price=product_data.price,
        stock=product_data.stock,
        category=product_data.category
    )

    db.add(new_product)
    db.commit()
    db.refresh(new_product)

    redis_client.delete(CACHE_KEY)

    return new_product


# Get all products (Redis caching)
@router.get("/", response_model=list[ProductResponse])
def get_products(db: Session = Depends(get_db)):

    cached_products = redis_client.get(CACHE_KEY)

    if cached_products:
        return json.loads(cached_products)

    products = db.query(Product).filter(
        Product.is_active == True
    ).all()

    product_data = [
        {
            "id": product.id,
            "name": product.name,
            "description": product.description,
            "price": str(product.price),
            "stock": product.stock,
            "category": product.category,
            "is_active": product.is_active
        }
        for product in products
    ]

    redis_client.setex(
        CACHE_KEY,
        CACHE_EXPIRY,
        json.dumps(product_data)
    )

    return product_data


# Get single product
@router.get("/{product_id}", response_model=ProductResponse)
def get_product(
    product_id: int,
    db: Session = Depends(get_db)
):
    product = db.query(Product).filter(
        Product.id == product_id,
        Product.is_active == True
    ).first()

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    return product


# Update product (Admin only)
@router.put("/{product_id}", response_model=ProductResponse)
def update_product(
    product_id: int,
    product_data: ProductUpdate,
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user)
):
    product = db.query(Product).filter(
        Product.id == product_id
    ).first()

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    update_data = product_data.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(product, key, value)

    db.commit()
    db.refresh(product)

    redis_client.delete(CACHE_KEY)

    return product


# Delete product (Admin only)
@router.delete("/{product_id}")
def delete_product(
    product_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user)
):
    product = db.query(Product).filter(
        Product.id == product_id
    ).first()

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    db.delete(product)
    db.commit()

    redis_client.delete(CACHE_KEY)

    return {
        "message": "Product deleted successfully"
    }
