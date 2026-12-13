from datetime import date

from flask import Blueprint, abort, jsonify, render_template, request

from algorithms.binary_search import lower_bound, upper_bound
from algorithms.segment_tree import SegmentTree
from database.db import query, query_one

bp = Blueprint("history", __name__)


@bp.route("/history")
def page():
    products = query(
        "SELECT id, product_name AS name FROM products WHERE id IN"
        " (SELECT product_id FROM price_history) ORDER BY product_name")
    return render_template("price_history.html", products=products,
                           selected=request.args.get("product", type=int))


@bp.route("/api/history/<int:product_id>")
def data(product_id):
    if not query_one("SELECT id FROM products WHERE id = ?", (product_id,)):
        abort(404)
    start, end = request.args.get("from", ""), request.args.get("to", "")
    try:
        for value in (start, end):
            if value:
                date.fromisoformat(value)
    except ValueError:
        return jsonify(error="Dates must be in YYYY-MM-DD format."), 400
    if start and end and start > end:
        return jsonify(error="The start date is after the end date."), 400

    rows = query(
        "SELECT h.price, substr(h.recorded_at, 1, 10) AS day, s.seller_name AS seller"
        " FROM price_history h JOIN sellers s ON s.id = h.seller_id"
        " WHERE h.product_id = ? ORDER BY h.recorded_at, h.id", (product_id,))

    # Rows are ordered by date: binary search turns dates into positions,
    # then the segment tree aggregates the prices at those positions.
    days = [r["day"] for r in rows]
    first = lower_bound(days, start) if start else 0
    last = (upper_bound(days, end) if end else len(days)) - 1
    stats = SegmentTree([r["price"] for r in rows]).query(first, last)
    return jsonify(rows=rows[first:last + 1], stats=stats)
