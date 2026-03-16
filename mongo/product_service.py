from bson import ObjectId
from .mongo_client import db


def normalize_product(product):
    return {
        "id": str(product.get("_id")),
        "name": product.get("name", ""),
        "price": product.get("price", 0),
        "status": product.get("status", "In stock"),
        "image": product.get("image", ""),
        "images": product.get("images", []),  # доп. фото для галереи
        "description": product.get("description", ""),
        "game": product.get("game", ""),
        "material": product.get("material", ""),
        "size": product.get("size", ""),
        "details": product.get("details", []),
        "specifications": product.get("specifications", {}),
    }


def get_all_products():
    products = db.product.find()
    return [normalize_product(p) for p in products]


def get_product_by_id(product_id):
    product = db.product.find_one({"_id": ObjectId(product_id)})
    if product:
        return normalize_product(product)
    return None


def get_related_products(current_product_id, limit=4):
    products = db.product.find(
        {"_id": {"$ne": ObjectId(current_product_id)}}
    ).limit(limit)
    return [normalize_product(p) for p in products]
