
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import User, Cart, CartItem, Dish, Restaurant
from app.schemas import AddToCartRequest, UpdateCartItemRequest


router = APIRouter(
    prefix="/cart",
    tags=["Cart"]
)


def validate_dish_for_user(dish, user, db):
    restaurant = db.query(Restaurant).filter(
        Restaurant.id == dish.restaurant_id
    ).first()

    if restaurant is None:
        raise HTTPException(status_code=404, detail="Restaurant not found")

    if not restaurant.is_open:
        raise HTTPException(status_code=400, detail="Restaurant is currently closed")

    if user.diet == "veg" and dish.veg_type != "veg":
        raise HTTPException(status_code=400, detail="This dish does not match your vegetarian diet")

    if user.diet == "jain" and (
        dish.veg_type != "veg" or not dish.jain_friendly
    ):
        raise HTTPException(status_code=400, detail="This dish is not Jain-friendly")

    if user.diet == "eggetarian" and dish.veg_type not in ["veg", "egg"]:
        raise HTTPException(status_code=400, detail="This dish does not match your eggetarian diet")

    user_allergens = {
        str(a).strip().lower() for a in (user.allergens or [])
    }

    dish_allergens = {
        str(a).strip().lower() for a in (dish.allergens or [])
    }

    if user_allergens.intersection(dish_allergens):
        raise HTTPException(
            status_code=400,
            detail="This dish contains an allergen from your profile"
        )

    return restaurant


@router.post("/add")
def add_to_cart(
    item: AddToCartRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    dish = db.query(Dish).filter(Dish.id == item.dish_id).first()

    if dish is None:
        raise HTTPException(status_code=404, detail="Dish not found")

    restaurant = validate_dish_for_user(dish, current_user, db)

    cart = db.query(Cart).filter(
        Cart.user_id == current_user.id
    ).first()

    if cart is None:
        cart = Cart(user_id=current_user.id)
        db.add(cart)
        db.flush()

    existing_items = db.query(CartItem).filter(
        CartItem.cart_id == cart.id
    ).all()

    for existing_item in existing_items:
        existing_dish = db.query(Dish).filter(
            Dish.id == existing_item.dish_id
        ).first()

        if existing_dish and existing_dish.restaurant_id != restaurant.id:
            raise HTTPException(
                status_code=400,
                detail="Your cart already contains items from another restaurant. Clear your cart first."
            )

    cart_item = db.query(CartItem).filter(
        CartItem.cart_id == cart.id,
        CartItem.dish_id == item.dish_id
    ).first()

    if cart_item:
        cart_item.quantity += item.quantity
    else:
        cart_item = CartItem(
            cart_id=cart.id,
            dish_id=item.dish_id,
            quantity=item.quantity
        )
        db.add(cart_item)

    db.commit()
    db.refresh(cart_item)

    return {
        "message": "Item added to cart successfully",
        "dish_name": dish.name,
        "quantity": cart_item.quantity,
        "restaurant": restaurant.name
    }


@router.get("/")
def view_cart(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    cart = db.query(Cart).filter(
        Cart.user_id == current_user.id
    ).first()

    if cart is None:
        return {"items": [], "total_amount": 0}

    cart_items = db.query(CartItem).filter(
        CartItem.cart_id == cart.id
    ).all()

    items = []
    total_amount = 0

    for cart_item in cart_items:
        dish = db.query(Dish).filter(
            Dish.id == cart_item.dish_id
        ).first()

        if dish is None:
            continue

        subtotal = dish.price * cart_item.quantity

        items.append({
            "dish_id": dish.id,
            "dish_name": dish.name,
            "quantity": cart_item.quantity,
            "unit_price": dish.price,
            "subtotal": subtotal
        })

        total_amount += subtotal

    return {
        "items": items,
        "total_amount": total_amount
    }


@router.delete("/clear")
def clear_cart(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    cart = db.query(Cart).filter(
        Cart.user_id == current_user.id
    ).first()

    if cart is None:
        return {
            "message": "Cart is already empty",
            "items_removed": 0
        }

    deleted_count = db.query(CartItem).filter(
        CartItem.cart_id == cart.id
    ).delete(synchronize_session=False)

    db.commit()

    return {
        "message": "Cart cleared successfully",
        "items_removed": deleted_count
    }


@router.put("/update/{dish_id}")
def update_cart_item(
    dish_id: str,
    item: UpdateCartItemRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    cart = db.query(Cart).filter(
        Cart.user_id == current_user.id
    ).first()

    if cart is None:
        raise HTTPException(status_code=404, detail="Cart not found")

    cart_item = db.query(CartItem).filter(
        CartItem.cart_id == cart.id,
        CartItem.dish_id == dish_id
    ).first()

    if cart_item is None:
        raise HTTPException(status_code=404, detail="Dish not found in cart")

    dish = db.query(Dish).filter(Dish.id == dish_id).first()

    if dish is None:
        raise HTTPException(status_code=404, detail="Dish not found")

    validate_dish_for_user(dish, current_user, db)

    cart_item.quantity = item.quantity
    db.commit()

    return {
        "message": "Cart quantity updated successfully",
        "dish_id": dish_id,
        "quantity": cart_item.quantity
    }
