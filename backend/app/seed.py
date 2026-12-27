import json
from pathlib import Path

from app.database import SessionLocal
from app import models


# Dataset folder ka path
BASE_DIR = Path(__file__).resolve().parents[2]
DATASET_DIR = BASE_DIR / "twiggy_genie_v1"


def load_json(filename):
    file_path = DATASET_DIR / filename

    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


def seed_database():
    db = SessionLocal()

    try:
        # Load JSON files
        restaurants = load_json("restaurants.json")
        dishes = load_json("dishes.json")

        # Insert restaurants
        for item in restaurants:
            restaurant = models.Restaurant(
                id=item["id"],
                name=item["name"],
                city=item["city"],
                cuisine=item["cuisine"],
                description=item["description"],
                latitude=item["lat"],
                longitude=item["lng"],
                rating=item["rating"],
                open_hours=item["open_hours"],
                is_open=item["is_open"],
                price_band=str(item["price_band"])
            )

            db.merge(restaurant)

        # Insert dishes
        for item in dishes:
            dish = models.Dish(
                id=item["id"],
                restaurant_id=item["restaurant_id"],
                name=item["name"],
                veg_type=item["veg_type"],
                jain_friendly=item["jain_friendly"],
                spice_level=item["spice_level"],
                allergens=item["allergens"],
                price=item["price"],
                prep_minutes=item["prep_minutes"],
                rating=item["rating"]
            )

            db.merge(dish)

        db.commit()

        print("Database seeding completed successfully!")
        print(f"Restaurants processed: {len(restaurants)}")
        print(f"Dishes processed: {len(dishes)}")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_database()