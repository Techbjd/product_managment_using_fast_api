"""Seed the product database with categories, subcategories and fake products.

Usage:
    python seed.py                # adds 200 products
    python seed.py 50             # adds 50 products
    python seed.py --reset 200    # wipe data first, then add 200 products
"""

import random
import sys
from decimal import Decimal

from sqlalchemy.orm import Session

from server.config.db.database import SessionLocal
from server.models import Category, Product, Subcategory

ADJECTIVES = [
    "Premium", "Compact", "Wireless", "Eco", "Deluxe", "Smart", "Classic",
    "Portable", "Ultra", "Mini", "Pro", "Vintage", "Modern", "Heavy-Duty",
    "Lightweight", "Ergonomic", "Foldable", "Rechargeable", "Waterproof",
    "Stainless",
]

CATEGORY_TREE = {
    "Electronics": ["Audio", "Computers", "Mobile", "Wearables"],
    "Clothing": ["Men", "Women", "Shoes", "Accessories"],
    "Home": ["Furniture", "Lighting", "Kitchen", "Decor"],
    "Sports": ["Fitness", "Outdoor", "Cycling", "Team Sports"],
    "Books": ["Fiction", "Non-Fiction", "Reference", "Children"],
    "Beauty": ["Skincare", "Haircare", "Makeup", "Fragrance"],
    "Toys": ["Educational", "Electronic", "Outdoor", "Collectibles"],
    "Groceries": ["Beverages", "Snacks", "Pantry", "Organic"],
    "Automotive": ["Tires", "Car Care", "Interior", "Tools"],
    "Office": ["Stationery", "Furniture", "Electronics", "Organization"],
}

NOUNS = {
    "Electronics": ["Headphones", "Keyboard", "Mouse", "Monitor", "Speaker",
                    "Webcam", "Charger", "Tablet", "Smartwatch", "Router"],
    "Clothing": ["T-Shirt", "Jeans", "Jacket", "Hoodie", "Sneakers", "Dress",
                 "Scarf", "Socks", "Cap", "Sweater"],
    "Home": ["Lamp", "Chair", "Desk", "Sofa", "Rug", "Curtain", "Pillow",
             "Mug", "Vase", "Shelf"],
    "Sports": ["Dumbbell", "Yoga Mat", "Bottle", "Backpack", "Tent", "Bicycle",
               "Gloves", "Jump Rope", "Ball", "Helmet"],
    "Books": ["Novel", "Cookbook", "Dictionary", "Journal", "Guide", "Almanac",
              "Anthology", "Manual", "Memoir", "Atlas"],
    "Beauty": ["Shampoo", "Lotion", "Serum", "Lipstick", "Perfume", "Cream",
               "Face Mask", "Cleanser", "Balm", "Scrub"],
    "Toys": ["Puzzle", "Robot", "Doll", "Building Blocks", "Drone", "Toy Car",
             "Train Set", "Kite", "Guitar", "Slime"],
    "Groceries": ["Coffee", "Tea", "Honey", "Pasta", "Rice", "Chocolate",
                  "Olive Oil", "Cereal", "Nuts", "Spices"],
    "Automotive": ["Tire", "Wiper", "Motor Oil", "Pump", "Seat Cover", "Light",
                   "Air Filter", "Battery", "Jack", "Mirror"],
    "Office": ["Notebook", "Pen", "Stapler", "Folder", "Calendar", "Marker",
               "Tape", "Paper Clip", "Binder", "Planner"],
}


def seed_categories(db: Session) -> dict[tuple[str, str], int]:
    """Create the category tree if missing.

    Args:
        db: Active SQLAlchemy session.

    Returns:
        Mapping of ``(category_name, subcategory_name)`` to subcategory id.
    """
    mapping: dict[tuple[str, str], int] = {}
    for category_name, subcategory_names in CATEGORY_TREE.items():
        category = (
            db.query(Category).filter(Category.name == category_name).first()
        )
        if category is None:
            category = Category(name=category_name)
            db.add(category)
            db.flush()

        for subcategory_name in subcategory_names:
            subcategory = (
                db.query(Subcategory)
                .filter(
                    Subcategory.category_id == category.id,
                    Subcategory.name == subcategory_name,
                )
                .first()
            )
            if subcategory is None:
                subcategory = Subcategory(
                    category_id=category.id, name=subcategory_name
                )
                db.add(subcategory)
                db.flush()
            mapping[(category_name, subcategory_name)] = subcategory.id

    db.commit()
    return mapping


def make_product(mapping: dict[tuple[str, str], int]) -> Product:
    """Build one random product linked to a real subcategory.

    Args:
        mapping: Subcategory ids returned by :func:`seed_categories`.

    Returns:
        An unsaved :class:`Product` instance.
    """
    category_name = random.choice(list(NOUNS))
    subcategory_name = random.choice(CATEGORY_TREE[category_name])
    name = (
        f"{random.choice(ADJECTIVES)} "
        f"{random.choice(NOUNS[category_name])} "
        f"{random.randint(100, 999)}"
    )
    return Product(
        name=name,
        subcategory_id=mapping[(category_name, subcategory_name)],
        price=Decimal(random.randint(100, 99999)) / 100,
        stock=random.randint(0, 500),
    )


def main() -> None:
    """Run the seeder from the command line."""
    args = [a for a in sys.argv[1:] if a != "--reset"]
    reset = "--reset" in sys.argv[1:]
    count = int(args[0]) if args else 200

    # Schema is owned by Alembic; this script only writes data.
    db = SessionLocal()
    try:
        if reset:
            db.query(Product).delete()
            db.query(Subcategory).delete()
            db.query(Category).delete()
            db.commit()

        mapping = seed_categories(db)
        before = db.query(Product).count()
        db.add_all(make_product(mapping) for _ in range(count))
        db.commit()
        after = db.query(Product).count()
        print(
            f"Inserted {count} products across "
            f"{len(CATEGORY_TREE)} categories. Rows: {before} -> {after}"
        )
    finally:
        db.close()


if __name__ == "__main__":
    main()
