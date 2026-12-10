
import logging
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models.cart import CartItem
from app.models.product import Product
from app.models.order import Order, OrderItem
from app.models.user import User
from app.schemas.order import OrderResponse, OrderStatusUpdate
from app.services.security import get_current_user, get_admin_user
from app.tasks.order_tasks import send_order_confirmation

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/orders",
    tags=["Orders"]
)


# Customer checkout
@router.post("/checkout", response_model=OrderResponse)
def checkout(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        cart_items = db.query(CartItem).filter(
            CartItem.user_id == current_user.id
        ).order_by(CartItem.product_id).all()

        if not cart_items:
            raise HTTPException(
                status_code=400,
                detail="Your cart is empty"
            )

        products = {}
        total_amount = Decimal("0.00")

        for cart_item in cart_items:
            product = db.query(Product).filter(
                Product.id == cart_item.product_id
            ).with_for_update().first()

            if not product or not product.is_active:
                raise HTTPException(
                    status_code=404,
                    detail=f"Product {cart_item.product_id} is not available"
                )

            if product.stock < cart_item.quantity:
                raise HTTPException(
                    status_code=400,
                    detail=f"Insufficient stock for {product.name}"
                )

            products[product.id] = product
            total_amount += product.price * cart_item.quantity

        new_order = Order(
            user_id=current_user.id,
            total_amount=total_amount,
            status="pending"
        )

        db.add(new_order)
        db.flush()

        for cart_item in cart_items:
            product = products[cart_item.product_id]

            order_item = OrderItem(
                order_id=new_order.id,
                product_id=product.id,
                product_name=product.name,
                price=product.price,
                quantity=cart_item.quantity
            )

            db.add(order_item)
            product.stock -= cart_item.quantity
            db.delete(cart_item)

        db.commit()
        db.refresh(new_order)

        # Submit background task only after successful database commit
        try:
            send_order_confirmation.delay(
                new_order.id,
                current_user.email
            )
        except Exception:
            logger.exception(
                "Could not submit order confirmation task for order %s",
                new_order.id
            )

        order_items = db.query(OrderItem).filter(
            OrderItem.order_id == new_order.id
        ).all()

        return {
            "id": new_order.id,
            "total_amount": new_order.total_amount,
            "status": new_order.status,
            "created_at": new_order.created_at,
            "items": order_items
        }

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Something went wrong while creating your order"
        )


# Customer: View own orders
@router.get("/my-orders", response_model=list[OrderResponse])
def get_my_orders(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    orders = db.query(Order).filter(
        Order.user_id == current_user.id
    ).order_by(Order.created_at.desc()).all()

    result = []

    for order in orders:
        order_items = db.query(OrderItem).filter(
            OrderItem.order_id == order.id
        ).all()

        result.append({
            "id": order.id,
            "total_amount": order.total_amount,
            "status": order.status,
            "created_at": order.created_at,
            "items": order_items
        })

    return result


# Admin: View all customer orders
@router.get("/admin/all", response_model=list[OrderResponse])
def get_all_orders(
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user)
):
    orders = db.query(Order).order_by(
        Order.created_at.desc()
    ).all()

    result = []

    for order in orders:
        order_items = db.query(OrderItem).filter(
            OrderItem.order_id == order.id
        ).all()

        result.append({
            "id": order.id,
            "total_amount": order.total_amount,
            "status": order.status,
            "created_at": order.created_at,
            "items": order_items
        })

    return result


# Admin: Update order status
@router.patch("/{order_id}/status", response_model=OrderResponse)
def update_order_status(
    order_id: int,
    status_data: OrderStatusUpdate,
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user)
):
    try:
        order = db.query(Order).filter(
            Order.id == order_id
        ).with_for_update().first()

        if not order:
            raise HTTPException(
                status_code=404,
                detail="Order not found"
            )

        current_status = order.status
        new_status = status_data.status

        allowed_transitions = {
            "pending": ["confirmed", "cancelled"],
            "confirmed": ["shipped", "cancelled"],
            "shipped": ["delivered"],
            "delivered": [],
            "cancelled": []
        }

        if new_status not in allowed_transitions.get(current_status, []):
            raise HTTPException(
                status_code=400,
                detail=f"Cannot change order status from {current_status} to {new_status}"
            )

        # Return stock when an order is cancelled
        if new_status == "cancelled":
            order_items = db.query(OrderItem).filter(
                OrderItem.order_id == order.id
            ).all()

            for item in order_items:
                product = db.query(Product).filter(
                    Product.id == item.product_id
                ).with_for_update().first()

                if product:
                    product.stock += item.quantity

        order.status = new_status

        db.commit()
        db.refresh(order)

        order_items = db.query(OrderItem).filter(
            OrderItem.order_id == order.id
        ).all()

        return {
            "id": order.id,
            "total_amount": order.total_amount,
            "status": order.status,
            "created_at": order.created_at,
            "items": order_items
        }

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Something went wrong while updating the order"
        )
