
import uuid

from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.security import create_access_token, hash_password


router = APIRouter(
    prefix="/api/eval",
    tags=["Evaluation"]
)


class EvalTokenRequest(BaseModel):
    diet: Literal["veg", "jain", "eggetarian", "nonveg"]
    allergens: list[str] = Field(default_factory=list)
    city: str = Field(min_length=1)
    budget: float = Field(default=500, gt=0)


@router.post("/token")
def create_eval_token(
    profile: EvalTokenRequest,
    db: Session = Depends(get_db)
):
    try:
        unique_id = uuid.uuid4().hex

        user = User(
            name="Evaluation User",
            email=f"eval-{unique_id}@twiggy-genie.local",
            password_hash=hash_password(uuid.uuid4().hex),
            city=profile.city.strip(),
            address=f"{profile.city.strip()}, India",
            diet=profile.diet,
            allergens=profile.allergens,
            default_budget=profile.budget
        )

        db.add(user)
        db.commit()
        db.refresh(user)

        token = create_access_token(user.id)

        return {"token": token}

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to create evaluation token"
        )
