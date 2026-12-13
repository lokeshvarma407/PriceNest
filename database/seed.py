"""Create SIMULATED demonstration data. Brands and products are fictional.

Run:  python -m database.seed          (only seeds an empty database)
      python -m database.seed --reset  (deletes everything and seeds again)
"""
import random
import sys
from datetime import date, timedelta

from config import Config
from database.db import connect, init_db

SELLERS = [
    ("Amazon", "https://www.amazon.in"),
    ("Flipkart", "https://www.flipkart.com"),
    ("Croma", "https://www.croma.com"),
    ("Reliance Digital", "https://www.reliancedigital.in"),
]

# category: (image, brands, series names, price range, specification options)
CATALOGUE = {
    "Smartphones": ("smartphones", ["Nimbus", "Veltro", "Orvane", "Kestrel"],
        ["Aero", "Pulse", "Edge", "Nova"], (8999, 74999),
        [("RAM", ["6 GB", "8 GB", "12 GB"]), ("Storage", ["128 GB", "256 GB"]),
         ("Display", ['6.5" LCD', '6.7" AMOLED']), ("Battery", ["5000 mAh", "5500 mAh"])]),
    "Laptops": ("laptops", ["Vertex", "Lumora", "Cobalt", "Arcten"],
        ["Book", "Air", "Pro", "Studio"], (32999, 134999),
        [("RAM", ["8 GB", "16 GB", "32 GB"]), ("Storage", ["512 GB SSD", "1 TB SSD"]),
         ("Display", ['14" IPS', '15.6" IPS']), ("Weight", ["1.3 kg", "1.7 kg"])]),
    "Headphones": ("headphones", ["Sonara", "Echelon", "Tonik", "Murmur"],
        ["Buds", "Studio", "Wave", "Hush"], (799, 24999),
        [("Type", ["Over-ear", "In-ear", "On-ear"]), ("Battery", ["24 hours", "40 hours"]),
         ("Noise cancelling", ["Yes", "No"])]),
    "Smart Watches": ("watches", ["Chronix", "Pacer", "Halden", "Orbit"],
        ["Fit", "Active", "Trail", "Classic"], (1499, 29999),
        [("Display", ['1.4" AMOLED', '1.8" LCD']), ("Battery", ["7 days", "14 days"]),
         ("GPS", ["Yes", "No"])]),
    "Televisions": ("televisions", ["Lumen", "Kinora", "Vistral", "Aurel"],
        ["View", "Cinema", "Vision", "Frame"], (11999, 119999),
        [("Size", ['32"', '43"', '55"', '65"']), ("Resolution", ["HD", "Full HD", "4K"]),
         ("Refresh rate", ["60 Hz", "120 Hz"])]),
    "Home Appliances": ("appliances", ["Hearth", "Brisa", "Domova", "Everly"],
        ["Mixer", "Air Fryer", "Purifier", "Vacuum"], (1999, 34999),
        [("Power", ["750 W", "1200 W", "1500 W"]), ("Warranty", ["1 year", "2 years"])]),
    "Accessories": ("accessories", ["Tether", "Knack", "Grip", "Voltly"],
        ["Charger", "Power Bank", "Keyboard", "Mouse"], (299, 5999),
        [("Connectivity", ["USB-C", "Bluetooth"]), ("Warranty", ["6 months", "1 year"])]),
}
PRODUCTS_PER_CATEGORY = 16


def seed(path=Config.DATABASE_PATH, reset=False):
    init_db(path)
    conn = connect(path)
    if reset:
        for table in ("offers", "price_history", "product_prices", "products",
                      "categories", "sellers", "benchmark_results"):
            conn.execute(f"DELETE FROM {table}")
    if conn.execute("SELECT COUNT(*) FROM products").fetchone()[0]:
        conn.close()
        return False

    rng = random.Random(2026)
    today = date.today()
    seller_ids = [conn.execute(
        "INSERT INTO sellers (seller_name, seller_website) VALUES (?, ?)", s).lastrowid
        for s in SELLERS]

    number = 0
    for category, (image, brands, series, (low, high), specs) in CATALOGUE.items():
        category_id = conn.execute(
            "INSERT INTO categories (category_name) VALUES (?)", (category,)).lastrowid
        for i in range(PRODUCTS_PER_CATEGORY):
            number += 1
            brand = brands[i % 4]
            name = f"{brand} {series[(i // 4 + i) % 4]} {100 + i * 10}"
            spec_text = "\n".join(f"{k}: {rng.choice(v)}" for k, v in specs)
            product_id = conn.execute(
                "INSERT INTO products (product_name, brand, category_id, description,"
                " image_url, specifications) VALUES (?,?,?,?,?,?)",
                (name, brand, category_id,
                 f"{name} is a fictional {category.lower()} item created for this demonstration.",
                 f"/static/images/{image}.svg", spec_text)).lastrowid

            base = rng.randint(low, high)
            mrp = int(base * rng.uniform(1.08, 1.4)) // 10 * 10 + 9
            # every 9th product has a single seller (edge case)
            count = 1 if number % 9 == 0 else rng.randint(2, 4)
            for seller_id in rng.sample(seller_ids, count):
                price = min(int(base * rng.uniform(0.92, 1.08)), mrp)
                stock = rng.choices(["in_stock", "limited", "out_of_stock"], [8, 1, 1])[0]
                delivery = rng.choice(["Free delivery (sample)", "Delivery in 2-4 days (sample)", None])
                offer = rng.choice(["Bank card discount (sample)", "Exchange bonus (sample)",
                                    "No-cost EMI (sample)", ""])
                price_id = conn.execute(
                    "INSERT INTO product_prices (product_id, seller_id, price, original_price,"
                    " offer_description, delivery_info, stock_status) VALUES (?,?,?,?,?,?,?)",
                    (product_id, seller_id, price, mrp, offer, delivery, stock)).lastrowid
                if offer:
                    conn.execute(
                        "INSERT INTO offers (product_price_id, offer_type, offer_description,"
                        " eligibility, valid_until) VALUES (?,?,?,?,?)",
                        (price_id, offer.split()[0], offer, "Simulated terms",
                         str(today + timedelta(days=rng.randint(10, 60)))))
                # 26 weekly history points, walking backwards from today's price
                past = price
                for week in range(26):
                    conn.execute(
                        "INSERT INTO price_history (product_id, seller_id, price, recorded_at)"
                        " VALUES (?,?,?,?)",
                        (product_id, seller_id, past, str(today - timedelta(weeks=week))))
                    past = max(1, int(past * rng.uniform(0.97, 1.035)))
    conn.commit()
    conn.close()
    return True


if __name__ == "__main__":
    done = seed(reset="--reset" in sys.argv)
    print("Sample data created." if done else "Database already has data (use --reset).")
