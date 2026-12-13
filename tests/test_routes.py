import shutil
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from werkzeug.security import generate_password_hash

from app import create_app
from database.db import connect


class AppTestCase(unittest.TestCase):
    def setUp(self):
        folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, folder, True)
        self.path = Path(folder) / "test.db"
        self.app = create_app({"DATABASE_PATH": self.path, "TESTING": True})
        self.client = self.app.test_client()

    def sql(self, statement, args=()):
        conn = connect(self.path)
        try:
            rows = conn.execute(statement, args).fetchall()
            conn.commit()
            return rows
        finally:
            conn.close()  # a failed statement must not keep the database locked

    def token(self):
        self.client.get("/login")
        with self.client.session_transaction() as session:
            return session["csrf_token"]

    def post(self, url, data):
        return self.client.post(url, data={"csrf_token": self.token(), **data})

    def login(self, role):
        self.sql("INSERT INTO users (name, email, password_hash, role) VALUES ('T', ?, ?, ?)",
                 (f"{role}@example.com", generate_password_hash("password123"), role))
        return self.post("/login", {"email": f"{role}@example.com", "password": "password123"})

    def search(self, query=""):
        return self.client.get("/api/products" + query).get_json()


class PageTest(AppTestCase):
    def test_public_pages_load(self):
        for url in ("/", "/products", "/product/1", "/history", "/performance",
                    "/about", "/login", "/register"):
            self.assertEqual(self.client.get(url).status_code, 200, url)
        self.assertEqual(self.client.get("/product/99999").status_code, 404)

    def test_price_range_filter(self):
        data = self.search("?min_price=5000&max_price=10000")
        self.assertGreater(data["count"], 0)
        self.assertTrue(all(5000 <= p["price"] <= 10000 for p in data["products"]))
        prices = [p["price"] for p in data["products"]]
        self.assertEqual(prices, sorted(prices))

    def test_no_match_and_invalid_input(self):
        with patch("routes.products.search_live_products", return_value=[]):
            response = self.client.get("/api/products?q=zzzzzz")
        self.assertEqual(response.get_json()["count"], 0)
        self.assertTrue(response.get_json()["live"])
        for query in ("?min_price=abc", "?min_price=10&max_price=5", "?min_price=-1"):
            self.assertEqual(self.client.get("/api/products" + query).status_code, 400, query)

    def test_live_search_requires_key_without_falling_back_to_sample_data(self):
        self.app.config["SERPAPI_API_KEY"] = ""
        response = self.client.get("/api/products?q=wireless+headphones")
        self.assertEqual(response.status_code, 503)
        self.assertIn("SERPAPI_API_KEY", response.get_json()["error"])

    def test_live_search_uses_provider_for_arbitrary_query(self):
        self.app.config["SERPAPI_API_KEY"] = "test-key"
        with patch("routes.products.search_live_products", return_value=[]) as search:
            response = self.client.get("/api/products?q=wireless+headphones")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.get_json()["live"])
        search.assert_called_once_with("wireless headphones", "test-key", None, None, "price_asc")

    def test_history_statistics(self):
        data = self.client.get("/api/history/1").get_json()
        prices = [r["price"] for r in data["rows"]]
        self.assertEqual(data["stats"]["min"], min(prices))
        self.assertEqual(data["stats"]["max"], max(prices))
        empty = self.client.get("/api/history/1?from=1990-01-01&to=1990-02-01").get_json()
        self.assertEqual(empty["rows"], [])
        self.assertEqual(self.client.get("/api/history/1?from=bad").status_code, 400)

    def test_missing_price_and_single_seller(self):
        self.sql("DELETE FROM product_prices WHERE product_id = 1")
        self.assertIn(b"No seller has a price", self.client.get("/product/1").data)
        self.assertEqual(self.client.get("/product/9").status_code, 200)  # one seller

    def test_database_relationships(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.sql("INSERT INTO product_prices (product_id, seller_id, price) VALUES (9999,1,10)")
        self.sql("DELETE FROM products WHERE id = 2")
        for table in ("product_prices", "price_history"):
            self.assertEqual(self.sql(f"SELECT COUNT(*) FROM {table} WHERE product_id = 2")[0][0], 0)


class AuthTest(AppTestCase):
    def test_register_and_duplicate(self):
        form = {"name": "A", "email": "a@example.com", "password": "password123"}
        self.assertEqual(self.post("/register", form).status_code, 302)
        self.assertIn(b"already exists", self.post("/register", form).data)
        row = self.sql("SELECT password_hash, role FROM users")[0]
        self.assertNotEqual(row[0], "password123")
        self.assertEqual(row[1], "user")

    def test_admin_authorization(self):
        self.assertEqual(self.client.get("/admin/").status_code, 302)
        self.login("user")
        self.assertEqual(self.client.get("/admin/").status_code, 403)
        self.assertEqual(self.post("/admin/product/1/delete", {}).status_code, 403)
        self.login("admin")
        self.assertEqual(self.client.get("/admin/").status_code, 200)

    def test_csrf_is_required(self):
        self.assertEqual(self.client.post("/login", data={}).status_code, 400)

    def test_price_update_refreshes_search_and_history(self):
        self.login("admin")
        self.search()  # build the cached index first
        before = self.sql("SELECT COUNT(*) FROM price_history")[0][0]
        self.post("/admin/product/1", {"action": "save_price", "seller_id": "1",
                                       "price": "7", "stock_status": "in_stock"})
        found = self.search("?max_price=7")["products"]
        self.assertEqual([p["id"] for p in found], [1])
        self.assertEqual(self.sql("SELECT COUNT(*) FROM price_history")[0][0], before + 1)

    def test_admin_crud_and_validation(self):
        self.login("admin")
        form = {"product_name": "Test Item", "brand": "B", "category_id": "1"}
        self.post("/admin/", form)
        new_id = self.sql("SELECT id FROM products WHERE product_name='Test Item'")[0][0]
        self.post(f"/admin/product/{new_id}", {"action": "update", **form, "brand": "C"})
        self.assertEqual(self.sql("SELECT brand FROM products WHERE id=?", (new_id,))[0][0], "C")
        self.post(f"/admin/product/{new_id}", {"action": "save_price", "seller_id": "1",
                                               "price": "-5", "stock_status": "in_stock"})
        self.assertEqual(self.sql("SELECT COUNT(*) FROM product_prices WHERE product_id=?",
                                  (new_id,))[0][0], 0)
        self.post(f"/admin/product/{new_id}/delete", {})
        self.assertEqual(self.sql("SELECT COUNT(*) FROM products WHERE id=?", (new_id,))[0][0], 0)


if __name__ == "__main__":
    unittest.main()
