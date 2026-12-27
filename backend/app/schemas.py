from pydantic import BaseModel, Field
from typing import Optional


# Restaurant Response
class RestaurantResponse(BaseModel):
    id: str
    name: str
    city: str
    cuisine: Optional[str] = None
    description: Optional[str] = None
    rating: Optional[float] = None
    open_hours: Optional[str] = None
    is_open: bool
    price_band: Optional[str] = None


# Dish Response
class DishResponse(BaseModel):
    id: str
    restaurant_id: str
    name: str
    veg_type: Optional[str] = None
    jain_friendly: bool
    spice_level: Optional[int] = None
    allergens: list[str] = Field(default_factory=list)
    price: float
    prep_minutes: Optional[int] = None
    rating: Optional[float] = None

# Restaurant Search Request
class RestaurantSearchRequest(BaseModel):
    city: Optional[str] = None
    cuisine: Optional[str] = None
    veg_type: Optional[str] = None
    min_rating: Optional[float] = Field(default=None, ge=0, le=5)
    max_price: Optional[float] = Field(default=None, gt=0)


# Add to Cart Request
class AddToCartRequest(BaseModel):
    dish_id: str
    quantity: int = Field(default=1, ge=1, le=20)


# Update Cart Item Request
class UpdateCartItemRequest(BaseModel):
    quantity: int = Field(ge=1, le=20)

from typing import Literal


# User Signup Request
class UserCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: str
    password: str = Field(min_length=8)

    city: str
    address: str

    diet: Literal["veg", "nonveg", "jain", "eggetarian"] = "veg"
    allergens: list[str] = Field(default_factory=list)
    default_budget: float = Field(default=500, gt=0)


# User Login Request
class UserLogin(BaseModel):
    email: str
    password: str


# User Profile Response
class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    city: Optional[str] = None
    address: Optional[str] = None
    diet: str
    allergens: list[str] = Field(default_factory=list)
    default_budget: float

# Cart Item Response
class CartItemResponse(BaseModel):
    dish_id: str
    dish_name: str
    quantity: int
    unit_price: float
    subtotal: float


# Cart Response
class CartResponse(BaseModel):
    items: list[CartItemResponse]
    total_amount: float


# Order Response
class OrderResponse(BaseModel):
    id: int
    restaurant_id: str
    total_amount: float
    delivery_address: str
    status: str