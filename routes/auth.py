import functools
import re
import sqlite3

from flask import Blueprint, abort, flash, g, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from database.db import execute, query_one

bp = Blueprint("auth", __name__)


@bp.before_app_request
def load_user():
    user_id = session.get("user_id")
    g.user = query_one("SELECT id, name, email, role FROM users WHERE id = ?",
                       (user_id,)) if user_id else None


def admin_required(view):
    @functools.wraps(view)
    def wrapped(*args, **kwargs):
        if g.user is None:
            flash("Log in with an admin account to continue.", "danger")
            return redirect(url_for("auth.login"))
        if g.user["role"] != "admin":
            abort(403, "Only administrators can open this page.")
        return view(*args, **kwargs)
    return wrapped


@bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not name or len(name) > 80:
            flash("Enter your name (up to 80 characters).", "danger")
        elif not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            flash("Enter a valid email address.", "danger")
        elif len(password) < 8:
            flash("Use a password of at least 8 characters.", "danger")
        else:
            try:
                execute("INSERT INTO users (name, email, password_hash) VALUES (?,?,?)",
                        (name, email, generate_password_hash(password)))
                flash("Account created. You can log in now.", "success")
                return redirect(url_for("auth.login"))
            except sqlite3.IntegrityError:
                flash("An account with that email already exists.", "danger")
    return render_template("register.html")


@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = query_one("SELECT * FROM users WHERE email = ?",
                         (request.form.get("email", "").strip(),))
        if user and check_password_hash(user["password_hash"], request.form.get("password", "")):
            session.clear()
            session["user_id"] = user["id"]
            flash(f"Welcome, {user['name']}.", "success")
            return redirect(url_for("admin.dashboard" if user["role"] == "admin" else "products.home"))
        flash("Email or password is incorrect.", "danger")
    return render_template("login.html")


@bp.route("/logout", methods=["POST"])
def logout():
    session.clear()
    flash("You have logged out.", "success")
    return redirect(url_for("products.home"))
