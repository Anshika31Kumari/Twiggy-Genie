from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import Optional

from app.database import get_db
from app.models import Restaurant
from app.schemas import RestaurantResponse


router = APIRouter(
    prefix="/restaurants",
    tags=["Restaurants"]
)


@router.get("/", response_model=list[RestaurantResponse])
def get_restaurants(
    city: Optional[str] = None,
    cuisine: Optional[str] = None,
    min_rating: Optional[float] = None,
    db: Session = Depends(get_db)
):
    query = db.query(Restaurant)

    if city:
        query = query.filter(Restaurant.city == city)

    if cuisine:
        query = query.filter(Restaurant.cuisine == cuisine)

    if min_rating is not None:
        query = query.filter(Restaurant.rating >= min_rating)

    return query.all()