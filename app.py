import secrets
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, abort, render_template, request, session

load_dotenv(Path(__file__).with_name(".env"))

from config import Config
from database.db import close_db
from database.seed import seed
from routes import admin, auth, comparison, performance, price_history, products


def create_app(overrides=None):
    """Application factory: tests pass overrides such as a temporary database."""
    app = Flask(__name__)
    app.config.from_object(Config)
    app.config.update(overrides or {})

    seed(app.config["DATABASE_PATH"])  # creates and fills the database on first run
    app.teardown_appcontext(close_db)

    for module in (products, comparison, price_history, auth, admin, performance):
        app.register_blueprint(module.bp)

    @app.before_request
    def check_csrf():
        if request.method == "POST":
            sent = request.form.get("csrf_token") or request.headers.get("X-CSRF-Token", "")
            expected = session.get("csrf_token", "")
            if not expected or not secrets.compare_digest(sent.encode(), expected.encode()):
                abort(400, "Your session expired. Reload the page and try again.")

    def csrf_token():
        if "csrf_token" not in session:
            session["csrf_token"] = secrets.token_hex(16)
        return session["csrf_token"]

    app.jinja_env.globals["csrf_token"] = csrf_token
    app.jinja_env.filters["rupees"] = rupees

    @app.errorhandler(400)
    @app.errorhandler(403)
    @app.errorhandler(404)
    def error_page(error):
        return render_template("error.html", error=error), error.code

    return app


def rupees(value):
    """Indian digit grouping: 1234567 -> ₹12,34,567."""
    if value is None:
        return "—"
    text = str(int(round(value)))
    head, tail = text[:-3], text[-3:]
    groups = []
    while len(head) > 2:
        groups.insert(0, head[-2:])
        head = head[:-2]
    if head:
        groups.insert(0, head)
    return "₹" + ",".join(groups + [tail])


if __name__ == "__main__":
    create_app().run(debug=True)  # debug is for local development only
