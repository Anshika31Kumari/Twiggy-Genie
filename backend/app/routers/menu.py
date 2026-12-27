from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Restaurant, Dish
from app.schemas import DishResponse


router = APIRouter(
    prefix="/menu",
    tags=["Menu"]
)


@router.get("/{restaurant_id}", response_model=list[DishResponse])
def get_restaurant_menu(
    restaurant_id: str,
    db: Session = Depends(get_db)
):
    # Check whether restaurant exists
    restaurant = db.query(Restaurant).filter(
        Restaurant.id == restaurant_id
    ).first()

    if restaurant is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Restaurant not found"
        )

    # Fetch all dishes of the selected restaurant
    dishes = db.query(Dish).filter(
        Dish.restaurant_id == restaurant_id
    ).all()

    return dishes