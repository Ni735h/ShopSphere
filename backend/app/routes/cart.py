
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models.cart import CartItem
from app.models.product import Product
from app.models.user import User
from app.schemas.cart import (
    CartItemCreate,
    CartItemUpdate,
    CartResponse
)
from app.services.security import get_current_user

router = APIRouter(
    prefix="/cart",
    tags=["Shopping Cart"]
)


# ADD PRODUCT TO CART
@router.post("/items")
def add_to_cart(
    item_data: CartItemCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    product = db.query(Product).filter(
        Product.id == item_data.product_id,
        Product.is_active == True
    ).first()

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    existing_item = db.query(CartItem).filter(
        CartItem.user_id == current_user.id,
        CartItem.product_id == product.id
    ).first()

    new_quantity = item_data.quantity

    if existing_item:
        new_quantity += existing_item.quantity

    if new_quantity > product.stock:
        raise HTTPException(
            status_code=400,
            detail="Requested quantity exceeds available stock"
        )

    if existing_item:
        existing_item.quantity = new_quantity
    else:
        new_item = CartItem(
            user_id=current_user.id,
            product_id=product.id,
            quantity=item_data.quantity
        )
        db.add(new_item)

    db.commit()

    return {
        "message": "Product added to cart successfully"
    }


# VIEW MY CART
@router.get("/", response_model=CartResponse)
def get_cart(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    cart_items = db.query(CartItem, Product).join(
        Product,
        CartItem.product_id == Product.id
    ).filter(
        CartItem.user_id == current_user.id
    ).all()

    items = []
    total_amount = Decimal("0.00")
    total_items = 0

    for cart_item, product in cart_items:
        subtotal = product.price * cart_item.quantity

        items.append({
            "product_id": product.id,
            "product_name": product.name,
            "unit_price": product.price,
            "quantity": cart_item.quantity,
            "subtotal": subtotal
        })

        total_amount += subtotal
        total_items += cart_item.quantity

    return {
        "items": items,
        "total_items": total_items,
        "total_amount": total_amount
    }


# UPDATE CART QUANTITY
@router.put("/items/{product_id}")
def update_cart_item(
    product_id: int,
    item_data: CartItemUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    cart_item = db.query(CartItem).filter(
        CartItem.user_id == current_user.id,
        CartItem.product_id == product_id
    ).first()

    if not cart_item:
        raise HTTPException(
            status_code=404,
            detail="Cart item not found"
        )

    product = db.query(Product).filter(
        Product.id == product_id,
        Product.is_active == True
    ).first()

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not available"
        )

    if item_data.quantity > product.stock:
        raise HTTPException(
            status_code=400,
            detail="Requested quantity exceeds available stock"
        )

    cart_item.quantity = item_data.quantity

    db.commit()

    return {
        "message": "Cart quantity updated successfully"
    }


# REMOVE PRODUCT FROM CART
@router.delete("/items/{product_id}")
def remove_from_cart(
    product_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    cart_item = db.query(CartItem).filter(
        CartItem.user_id == current_user.id,
        CartItem.product_id == product_id
    ).first()

    if not cart_item:
        raise HTTPException(
            status_code=404,
            detail="Cart item not found"
        )

    db.delete(cart_item)
    db.commit()

    return {
        "message": "Product removed from cart successfully"
    }
