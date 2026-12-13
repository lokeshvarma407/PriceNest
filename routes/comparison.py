from flask import Blueprint, abort, render_template

from algorithms.merge_sort import merge_sort
from database.catalog import discount_of
from database.db import query, query_one

bp = Blueprint("comparison", __name__)


@bp.route("/product/<int:product_id>")
def detail(product_id):
    product = query_one(
        "SELECT p.*, c.category_name AS category FROM products p"
        " JOIN categories c ON c.id = p.category_id WHERE p.id = ?", (product_id,))
    if not product:
        abort(404)
    rows = query(
        "SELECT pp.*, s.seller_name, s.seller_website FROM product_prices pp"
        " JOIN sellers s ON s.id = pp.seller_id WHERE pp.product_id = ?", (product_id,))
    rows = merge_sort(rows, key=lambda r: r["price"])
    for row in rows:
        row["discount"] = discount_of(row)
        row["offers"] = query(
            "SELECT * FROM offers WHERE product_price_id = ?"
            " AND (valid_until IS NULL OR valid_until = '' OR valid_until >= date('now'))",
            (row["id"],))
    prices = [r["price"] for r in rows]
    stats = None
    if prices:
        stats = {"low": prices[0], "high": prices[-1], "average": sum(prices) / len(prices),
                 "difference": prices[-1] - prices[0]}
    specs = [line.split(":", 1) for line in product["specifications"].splitlines() if ":" in line]
    return render_template("product_detail.html", product=product, rows=rows,
                           stats=stats, specs=specs)
