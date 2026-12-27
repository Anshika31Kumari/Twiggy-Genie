
from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    Boolean,
    Text,
    ForeignKey,
    JSON,
    DateTime,
    UniqueConstraint
)
from sqlalchemy.sql import func

from app.database import Base


# User Table
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(150), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)

    city = Column(String(100))
    address = Column(Text)
    diet = Column(String(30), default="veg")
    allergens = Column(JSON, default=list)
    default_budget = Column(Float, default=500)


# Restaurant Table
class Restaurant(Base):
    __tablename__ = "restaurants"

    id = Column(String(10), primary_key=True)
    name = Column(String(150), nullable=False)
    city = Column(String(100), nullable=False, index=True)
    cuisine = Column(String(100))
    description = Column(Text)

    latitude = Column(Float)
    longitude = Column(Float)

    rating = Column(Float)
    open_hours = Column(String(100))
    is_open = Column(Boolean, default=True)
    price_band = Column(String(30))


# Dish Table
class Dish(Base):
    __tablename__ = "dishes"

    id = Column(String(10), primary_key=True)
    restaurant_id = Column(
        String(10),
        ForeignKey("restaurants.id"),
        nullable=False,
        index=True
    )

    name = Column(String(150), nullable=False)
    veg_type = Column(String(20))
    jain_friendly = Column(Boolean, default=False)
    spice_level = Column(Integer)
    allergens = Column(JSON, default=list)

    price = Column(Float, nullable=False)
    prep_minutes = Column(Integer)
    rating = Column(Float)


# Cart Table
class Cart(Base):
    __tablename__ = "carts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False,
        unique=True
    )

    created_at = Column(DateTime(timezone=True), server_default=func.now())


# Cart Item Table
class CartItem(Base):
    __tablename__ = "cart_items"

    id = Column(Integer, primary_key=True, index=True)
    cart_id = Column(
        Integer,
        ForeignKey("carts.id"),
        nullable=False
    )
    dish_id = Column(
        String(10),
        ForeignKey("dishes.id"),
        nullable=False
    )

    quantity = Column(Integer, default=1, nullable=False)

    __table_args__ = (
        UniqueConstraint("cart_id", "dish_id"),
    )


# Order Table
class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )
    restaurant_id = Column(
        String(10),
        ForeignKey("restaurants.id"),
        nullable=False
    )

    total_amount = Column(Float, nullable=False)
    delivery_address = Column(Text, nullable=False)
    status = Column(String(30), default="PLACED")

    created_at = Column(DateTime(timezone=True), server_default=func.now())


# Order Item Table
class OrderItem(Base):
    __tablename__ = "order_items"

    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(
        Integer,
        ForeignKey("orders.id"),
        nullable=False
    )
    dish_id = Column(String(10), ForeignKey("dishes.id"), nullable=False)

    dish_name = Column(String(150), nullable=False)
    quantity = Column(Integer, nullable=False)
    price = Column(Float, nullable=False)


# Order Confirmation Table
class OrderConfirmation(Base):
    __tablename__ = "order_confirmations"

    id = Column(String(100), primary_key=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    restaurant_id = Column(
        String(10),
        ForeignKey("restaurants.id"),
        nullable=False
    )

    total_amount = Column(Float, nullable=False)
    delivery_address = Column(Text, nullable=False)

    expires_at = Column(DateTime(timezone=True), nullable=False)
    is_used = Column(Boolean, default=False, nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )
