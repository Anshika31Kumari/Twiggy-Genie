
from datetime import datetime, timedelta, timezone
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import (
    User,
    Cart,
    CartItem,
    Dish,
    Restaurant,
    Order,
    OrderItem,
    OrderConfirmation
)


router = APIRouter(
    prefix="/orders",
    tags=["Orders"]
)


class PlaceOrderRequest(BaseModel):
    confirmation_id: str = Field(min_length=1)


# Preview Order
@router.post("/preview")
def preview_order(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    cart = db.query(Cart).filter(
        Cart.user_id == current_user.id
    ).first()

    if cart is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Your cart is empty"
        )

    cart_items = db.query(CartItem).filter(
        CartItem.cart_id == cart.id
    ).all()

    if not cart_items:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Your cart is empty"
        )

    items = []
    total_amount = 0
    restaurant_ids = set()

    for cart_item in cart_items:
        dish = db.query(Dish).filter(
            Dish.id == cart_item.dish_id
        ).first()

        if dish is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Dish {cart_item.dish_id} not found"
            )

        restaurant_ids.add(dish.restaurant_id)

        # Diet validation
        if current_user.diet == "veg" and dish.veg_type != "veg":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"{dish.name} does not match your vegetarian diet"
            )

        if current_user.diet == "eggetarian" and dish.veg_type == "nonveg":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"{dish.name} does not match your eggetarian diet"
            )

        if current_user.diet == "jain":
            if dish.veg_type != "veg" or not dish.jain_friendly:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"{dish.name} is not suitable for a Jain diet"
                )

        # Allergen validation
        user_allergens = {
            allergen.strip().lower()
            for allergen in (current_user.allergens or [])
        }

        dish_allergens = {
            allergen.strip().lower()
            for allergen in (dish.allergens or [])
        }

        matching_allergens = user_allergens.intersection(dish_allergens)

        if matching_allergens:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"{dish.name} contains your restricted allergen(s): "
                       f"{', '.join(sorted(matching_allergens))}"
            )

        subtotal = dish.price * cart_item.quantity
        total_amount += subtotal

        items.append({
            "dish_id": dish.id,
            "dish_name": dish.name,
            "quantity": cart_item.quantity,
            "unit_price": dish.price,
            "subtotal": subtotal
        })

    if len(restaurant_ids) != 1:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Please order dishes from only one restaurant at a time"
        )

    restaurant_id = next(iter(restaurant_ids))

    restaurant = db.query(Restaurant).filter(
        Restaurant.id == restaurant_id
    ).first()

    if restaurant is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Restaurant not found"
        )

    if not restaurant.is_open:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This restaurant is currently closed and cannot accept orders"
        )

    if not current_user.address:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Please add your delivery address to your profile"
        )

    confirmation_id = str(uuid4())

    expires_at = datetime.now(timezone.utc) + timedelta(minutes=10)

    confirmation = OrderConfirmation(
        id=confirmation_id,
        user_id=current_user.id,
        restaurant_id=restaurant_id,
        total_amount=total_amount,
        delivery_address=current_user.address,
        expires_at=expires_at,
        is_used=False
    )

    db.add(confirmation)
    db.commit()

    return {
        "message": "Order preview generated successfully",
        "confirmation_id": confirmation_id,
        "expires_in_minutes": 10,
        "restaurant": restaurant.name,
        "items": items,
        "total_amount": total_amount,
        "delivery_address": current_user.address,
        "next_step": "Use this confirmation_id to place the order after user approval"
    }


# Place Order
@router.post("/place")
def place_order(
    request: PlaceOrderRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    confirmation = db.query(OrderConfirmation).filter(
        OrderConfirmation.id == request.confirmation_id,
        OrderConfirmation.user_id == current_user.id
    ).first()

    if confirmation is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invalid confirmation ID"
        )

    if confirmation.is_used:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This confirmation ID has already been used"
        )

    expires_at = confirmation.expires_at

    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)

    if datetime.now(timezone.utc) > expires_at:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Confirmation ID has expired. Please preview your order again"
        )

    cart = db.query(Cart).filter(
        Cart.user_id == current_user.id
    ).first()

    if cart is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Your cart is empty"
        )

    cart_items = db.query(CartItem).filter(
        CartItem.cart_id == cart.id
    ).all()

    if not cart_items:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Your cart is empty"
        )

    restaurant_ids = set()
    total_amount = 0
    order_items_data = []

    user_allergens = {
        allergen.strip().lower()
        for allergen in (current_user.allergens or [])
    }

    for cart_item in cart_items:
        dish = db.query(Dish).filter(
            Dish.id == cart_item.dish_id
        ).first()

        if dish is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Dish {cart_item.dish_id} not found"
            )

        restaurant_ids.add(dish.restaurant_id)

        # Recheck diet
        if current_user.diet == "veg" and dish.veg_type != "veg":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"{dish.name} does not match your vegetarian diet"
            )

        if current_user.diet == "eggetarian" and dish.veg_type == "nonveg":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"{dish.name} does not match your eggetarian diet"
            )

        if current_user.diet == "jain":
            if dish.veg_type != "veg" or not dish.jain_friendly:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"{dish.name} is not suitable for a Jain diet"
                )

        # Recheck allergens
        dish_allergens = {
            allergen.strip().lower()
            for allergen in (dish.allergens or [])
        }

        matching_allergens = user_allergens.intersection(dish_allergens)

        if matching_allergens:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"{dish.name} contains your restricted allergen(s)"
            )

        subtotal = dish.price * cart_item.quantity
        total_amount += subtotal

        order_items_data.append({
            "dish_id": dish.id,
            "dish_name": dish.name,
            "quantity": cart_item.quantity,
            "price": dish.price
        })

    # Verify the same restaurant
    if len(restaurant_ids) != 1:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Please order dishes from only one restaurant at a time"
        )

    restaurant_id = next(iter(restaurant_ids))

    if restaurant_id != confirmation.restaurant_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Your cart has changed. Please preview your order again"
        )

    # Verify restaurant is still open
    restaurant = db.query(Restaurant).filter(
        Restaurant.id == restaurant_id
    ).first()

    if restaurant is None or not restaurant.is_open:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Restaurant is unavailable or closed"
        )

    # Verify amount has not changed
    if abs(total_amount - confirmation.total_amount) > 0.001:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Your cart total has changed. Please preview your order again"
        )

    try:
        new_order = Order(
            user_id=current_user.id,
            restaurant_id=restaurant_id,
            total_amount=total_amount,
            delivery_address=confirmation.delivery_address,
            status="PLACED"
        )

        db.add(new_order)
        db.flush()

        # Create order items
        for item in order_items_data:
            order_item = OrderItem(
                order_id=new_order.id,
                dish_id=item["dish_id"],
                dish_name=item["dish_name"],
                quantity=item["quantity"],
                price=item["price"]
            )

            db.add(order_item)

        confirmation.is_used = True

        # Clear cart
        for cart_item in cart_items:
            db.delete(cart_item)

        db.commit()
        db.refresh(new_order)

        return {
            "message": "Order placed successfully",
            "order_id": new_order.id,
            "restaurant_id": new_order.restaurant_id,
            "total_amount": new_order.total_amount,
            "delivery_address": new_order.delivery_address,
            "status": new_order.status
        }

    except Exception:
        db.rollback()
        raise


# Track Order
@router.get("/track/{order_id}")
def track_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == current_user.id
    ).first()

    if order is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )

    order_items = db.query(OrderItem).filter(
        OrderItem.order_id == order.id
    ).all()

    items = []

    for item in order_items:
        items.append({
            "dish_id": item.dish_id,
            "dish_name": item.dish_name,
            "quantity": item.quantity,
            "price": item.price,
            "subtotal": item.price * item.quantity
        })

    return {
        "message": "Order details fetched successfully",
        "order_id": order.id,
        "restaurant_id": order.restaurant_id,
        "items": items,
        "total_amount": order.total_amount,
        "delivery_address": order.delivery_address,
        "status": order.status,
        "created_at": order.created_at
    }


# Cancel Order
@router.post("/cancel/{order_id}")
def cancel_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Find order belonging to the logged-in user
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == current_user.id
    ).first()

    if order is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )

    # Only allow cancellation before delivery starts
    cancellable_statuses = [
        "PLACED",
        "ACCEPTED",
        "PREPARING"
    ]

    if order.status not in cancellable_statuses:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Order cannot be cancelled because its current status is {order.status}"
        )

    try:
        order.status = "CANCELLED"

        db.commit()
        db.refresh(order)

        return {
            "message": "Order cancelled successfully",
            "order_id": order.id,
            "status": order.status
        }

    except Exception:
        db.rollback()
        raise


# Order Status Simulator
@router.post("/simulate/{order_id}")
def simulate_order_status(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Find an order belonging to the logged-in user
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == current_user.id
    ).first()

    if order is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )

    status_flow = [
        "PLACED",
        "ACCEPTED",
        "PREPARING",
        "OUT_FOR_DELIVERY",
        "DELIVERED"
    ]

    if order.status == "CANCELLED":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cancelled orders cannot be advanced"
        )

    if order.status == "DELIVERED":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Order has already been delivered"
        )

    if order.status not in status_flow:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Order has an unsupported status: {order.status}"
        )

    try:
        current_index = status_flow.index(order.status)
        previous_status = order.status
        order.status = status_flow[current_index + 1]

        db.commit()
        db.refresh(order)

        return {
            "message": "Order status updated by simulator",
            "order_id": order.id,
            "previous_status": previous_status,
            "current_status": order.status
        }

    except Exception:
        db.rollback()
        raise
