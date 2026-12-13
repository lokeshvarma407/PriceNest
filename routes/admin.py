import sqlite3
from datetime import date, datetime

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from database.catalog import clear_price_index
from database.db import execute, get_db, query, query_one
from routes.auth import admin_required

bp = Blueprint("admin", __name__, url_prefix="/admin")

STOCK = ("in_stock", "limited", "out_of_stock")


def _text(name, label, limit=200, required=True):
    value = request.form.get(name, "").strip()
    if required and not value:
        raise ValueError(f"{label} is required.")
    if len(value) > limit:
        raise ValueError(f"{label} is too long (maximum {limit} characters).")
    return value


def _price(name, label, required=True):
    value = request.form.get(name, "").strip()
    if not value and not required:
        return None
    if not value.isdecimal() or not 0 < int(value) <= 10_000_000:
        raise ValueError(f"{label} must be a whole number from 1 to 1,00,00,000.")
    return int(value)


def _url(name, label):
    value = _text(name, label, 500, required=False)
    if value and not value.startswith(("https://", "http://", "/static/")):
        raise ValueError(f"{label} must start with https://, http:// or /static/.")
    return value


def _product_form():
    category = request.form.get("category_id", type=int)
    if not query_one("SELECT id FROM categories WHERE id = ?", (category,)):
        raise ValueError("Choose a category.")
    return (_text("product_name", "Product name"), _text("brand", "Brand", 80), category,
            _text("description", "Description", 2000, False), _url("image_url", "Image URL"),
            _text("specifications", "Specifications", 2000, False))


def _require_product(product_id):
    product = query_one("SELECT * FROM products WHERE id = ?", (product_id,))
    if not product:
        abort(404)
    return product


@bp.route("/", methods=["GET", "POST"])
@admin_required
def dashboard():
    if request.method == "POST":
        try:
            if request.form.get("action") == "add_seller":
                execute("INSERT INTO sellers (seller_name, seller_website) VALUES (?,?)",
                        (_text("seller_name", "Seller name", 80), _url("seller_website", "Website")))
                flash("Seller added.", "success")
            else:
                new_id = execute(
                    "INSERT INTO products (product_name, brand, category_id, description,"
                    " image_url, specifications) VALUES (?,?,?,?,?,?)", _product_form())
                flash("Product added. Now add seller prices.", "success")
                return redirect(url_for("admin.product", product_id=new_id))
        except ValueError as error:
            flash(str(error), "danger")
        except sqlite3.IntegrityError:
            flash("That seller already exists.", "danger")
        return redirect(url_for("admin.dashboard"))
    return render_template(
        "admin.html",
        products=query("SELECT p.id, p.product_name, p.brand, c.category_name FROM products p"
                       " JOIN categories c ON c.id = p.category_id ORDER BY p.id DESC"),
        sellers=query("SELECT * FROM sellers ORDER BY id"),
        categories=query("SELECT * FROM categories ORDER BY id"))


@bp.route("/product/<int:product_id>", methods=["GET", "POST"])
@admin_required
def product(product_id):
    item = _require_product(product_id)
    if request.method == "POST":
        try:
            _handle_product_action(product_id, request.form.get("action"))
        except ValueError as error:
            flash(str(error), "danger")
        except sqlite3.IntegrityError:
            flash("The data was rejected by the database. Check the selected seller.", "danger")
        return redirect(url_for("admin.product", product_id=product_id))
    return render_template(
        "admin_product.html", product=item,
        categories=query("SELECT * FROM categories ORDER BY id"),
        sellers=query("SELECT * FROM sellers ORDER BY id"),
        prices=query("SELECT pp.*, s.seller_name FROM product_prices pp JOIN sellers s"
                     " ON s.id = pp.seller_id WHERE product_id = ? ORDER BY price", (product_id,)),
        offers=query("SELECT o.*, s.seller_name FROM offers o JOIN product_prices pp ON"
                     " pp.id = o.product_price_id JOIN sellers s ON s.id = pp.seller_id"
                     " WHERE pp.product_id = ?", (product_id,)),
        history=query("SELECT h.*, s.seller_name FROM price_history h JOIN sellers s ON"
                      " s.id = h.seller_id WHERE h.product_id = ?"
                      " ORDER BY h.recorded_at DESC, h.id DESC LIMIT 50", (product_id,)))


def _handle_product_action(product_id, action):
    if action == "update":
        execute("UPDATE products SET product_name=?, brand=?, category_id=?, description=?,"
                " image_url=?, specifications=? WHERE id=?", (*_product_form(), product_id))
        flash("Product updated.", "success")
    elif action == "save_price":  # adds a new seller price or updates an existing one
        seller = request.form.get("seller_id", type=int)
        price = _price("price", "Price")
        original = _price("original_price", "Original price", required=False)
        if original is not None and original < price:
            raise ValueError("Original price cannot be lower than the selling price.")
        stock = request.form.get("stock_status")
        if stock not in STOCK:
            raise ValueError("Choose a stock status.")
        db = get_db()
        with db:  # one transaction: current price and history change together
            old = db.execute("SELECT price FROM product_prices WHERE product_id=? AND seller_id=?",
                             (product_id, seller)).fetchone()
            db.execute(
                "INSERT INTO product_prices (product_id, seller_id, price, original_price,"
                " offer_description, delivery_info, stock_status) VALUES (?,?,?,?,?,?,?)"
                " ON CONFLICT(product_id, seller_id) DO UPDATE SET price=excluded.price,"
                " original_price=excluded.original_price,"
                " offer_description=excluded.offer_description,"
                " delivery_info=excluded.delivery_info, stock_status=excluded.stock_status,"
                " updated_at=CURRENT_TIMESTAMP",
                (product_id, seller, price, original, _text("offer_description", "Offer", 300, False),
                 _text("delivery_info", "Delivery", 100, False) or None, stock))
            if old is None or old["price"] != price:
                db.execute("INSERT INTO price_history (product_id, seller_id, price, recorded_at)"
                           " VALUES (?,?,?,?)",
                           (product_id, seller, price, datetime.now().isoformat(" ", "seconds")))
        clear_price_index()
        flash("Price saved.", "success")
    elif action == "delete_price":
        execute("DELETE FROM product_prices WHERE id=? AND product_id=?",
                (request.form.get("price_id", type=int), product_id))
        clear_price_index()
        flash("Seller price removed.", "success")
    elif action == "add_offer":
        price_id = request.form.get("price_id", type=int)
        if not query_one("SELECT id FROM product_prices WHERE id=? AND product_id=?",
                         (price_id, product_id)):
            raise ValueError("Choose a seller price for the offer.")
        until = request.form.get("valid_until", "").strip()
        if until:
            date.fromisoformat(until)
        execute("INSERT INTO offers (product_price_id, offer_type, offer_description,"
                " eligibility, valid_until) VALUES (?,?,?,?,?)",
                (price_id, _text("offer_type", "Offer type", 40),
                 _text("offer_description", "Offer description", 300),
                 _text("eligibility", "Eligibility", 300, False), until or None))
        flash("Offer added.", "success")
    elif action == "delete_offer":
        execute("DELETE FROM offers WHERE id=? AND product_price_id IN"
                " (SELECT id FROM product_prices WHERE product_id=?)",
                (request.form.get("offer_id", type=int), product_id))
        flash("Offer removed.", "success")
    else:
        abort(400)


@bp.route("/product/<int:product_id>/delete", methods=["POST"])
@admin_required
def delete_product(product_id):
    _require_product(product_id)
    execute("DELETE FROM products WHERE id = ?", (product_id,))  # prices and history cascade
    clear_price_index()
    flash("Product deleted.", "success")
    return redirect(url_for("admin.dashboard"))
