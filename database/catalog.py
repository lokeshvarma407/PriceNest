"""Product search, filtering and sorting, built on the project's own algorithms."""
from flask import current_app

from algorithms.binary_search import range_query
from algorithms.linear_search import linear_search
from algorithms.merge_sort import merge_sort
from database.db import query

AVAILABLE = ("in_stock", "limited")


def price_index():
    """All offers sorted by price, cached until the data changes."""
    index = current_app.extensions.get("price_index")
    if index is None:
        offers = query("SELECT product_id, seller_id, price, original_price, stock_status"
                       " FROM product_prices")
        offers = merge_sort(offers, key=lambda o: o["price"])
        index = ([o["price"] for o in offers], offers)
        current_app.extensions["price_index"] = index
    return index


def clear_price_index():
    current_app.extensions.pop("price_index", None)


def discount_of(offer):
    original = offer.get("original_price")
    if not original:
        return 0
    return round((original - offer["price"]) * 100 / original)


def all_products():
    return query(
        "SELECT p.id, p.product_name AS name, p.brand, p.image_url, c.category_name AS category,"
        " (SELECT COUNT(*) FROM product_prices x WHERE x.product_id = p.id) AS sellers"
        " FROM products p JOIN categories c ON c.id = p.category_id ORDER BY p.id")


def search_products(q="", category="", brand="", seller_id=None, available=False,
                    min_price=None, max_price=None, sort="price_asc"):
    keys, offers = price_index()
    filtering_offers = any(v is not None for v in (seller_id, min_price, max_price)) or available

    # 1. Price range: two binary searches on the sorted index, O(log n + k).
    low = min_price if min_price is not None else 0
    high = max_price if max_price is not None else float("inf")
    best = {}  # product_id -> cheapest matching offer (offers arrive cheapest first)
    for offer in range_query(keys, offers, low, high):
        if seller_id is not None and offer["seller_id"] != seller_id:
            continue
        if available and offer["stock_status"] not in AVAILABLE:
            continue
        best.setdefault(offer["product_id"], offer)

    # 2. Text, category and brand: a linear scan of the products.
    words = q.lower().split()

    def matches(p):
        text = f"{p['name']} {p['brand']} {p['category']}".lower()
        return (all(w in text for w in words)
                and (not category or p["category"] == category)
                and (not brand or p["brand"] == brand)
                and (not filtering_offers or p["id"] in best))

    results = linear_search(all_products(), matches)
    for p in results:
        offer = best.get(p["id"])
        p["price"] = offer["price"] if offer else None
        p["original_price"] = offer["original_price"] if offer else None
        p["discount"] = discount_of(offer) if offer else 0

    # 3. Sort with merge sort. Products without a price always go last.
    if sort == "price_desc":
        return merge_sort(results, key=lambda p: -p["price"] if p["price"] else float("inf"))
    if sort == "discount":
        return merge_sort(results, key=lambda p: p["discount"], reverse=True)
    if sort == "name":
        return merge_sort(results, key=lambda p: p["name"].lower())
    return merge_sort(results, key=lambda p: p["price"] or float("inf"))
