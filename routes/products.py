from flask import Blueprint, current_app, jsonify, render_template, request

from algorithms.merge_sort import merge_sort
from database.catalog import search_products
from database.db import query
from integrations.google_shopping import GoogleShoppingError, search_products as search_live_products

bp = Blueprint("products", __name__)


def _int_arg(name):
    """Optional non-negative whole number from the query string."""
    text = request.args.get(name, "").strip()
    if not text:
        return None
    if not text.isdecimal() or len(text) > 9:
        raise ValueError(f"{name.replace('_', ' ')} must be a whole number.")
    return int(text)


@bp.route("/")
def home():
    products = search_products()
    priced = [p for p in products if p["price"]]
    deals = merge_sort(priced, key=lambda p: p["discount"], reverse=True)[:4]
    widest = merge_sort(priced, key=lambda p: p["sellers"], reverse=True)[:4]
    categories = query("SELECT c.category_name AS name, COUNT(p.id) AS total FROM categories c"
                       " LEFT JOIN products p ON p.category_id = c.id GROUP BY c.id ORDER BY c.id")
    return render_template("index.html", deals=deals, featured=widest, categories=categories)


@bp.route("/products")
def listing():
    return render_template(
        "products.html",
        categories=query("SELECT category_name AS name FROM categories ORDER BY id"),
        brands=query("SELECT DISTINCT brand AS name FROM products ORDER BY brand"),
        sellers=query("SELECT id, seller_name AS name FROM sellers ORDER BY id"),
        top=query("SELECT MAX(price) AS top FROM product_prices")[0]["top"] or 100000)


@bp.route("/api/products")
def api_products():
    try:
        low, high, seller = _int_arg("min_price"), _int_arg("max_price"), _int_arg("seller")
    except ValueError as error:
        return jsonify(error=str(error)), 400
    if low is not None and high is not None and low > high:
        return jsonify(error="Minimum price cannot be higher than maximum price."), 400
    q = request.args.get("q", "").strip()[:100]
    sort = request.args.get("sort", "price_asc")
    if q:
        try:
            results = search_live_products(
                q, current_app.config["SERPAPI_API_KEY"], low, high, sort)
        except GoogleShoppingError as error:
            return jsonify(error=str(error)), error.status_code
        return jsonify(count=len(results), products=results, live=True,
                       provider="Google Shopping")

    results = search_products(
        q="", category=request.args.get("category", ""),
        brand=request.args.get("brand", ""), seller_id=seller,
        available=request.args.get("available") == "1", min_price=low, max_price=high,
        sort=sort)
    return jsonify(count=len(results), products=results, live=False)


@bp.route("/api/suggest")
def suggest():
    q = request.args.get("q", "").strip()[:100]
    if len(q) < 2:
        return jsonify([])
    return jsonify([p["name"] for p in search_products(q=q, sort="name")[:8]])


@bp.route("/about")
def about():
    return render_template("about.html")
