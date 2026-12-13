"""Live Google Shopping search through SerpApi."""
import json
import math
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, urlopen


class GoogleShoppingError(RuntimeError):
    def __init__(self, message, status_code=502):
        super().__init__(message)
        self.status_code = status_code


def _positive_number(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    if not math.isfinite(value) or value <= 0:
        return None
    return value


def _https_url(value):
    if not isinstance(value, str):
        return None
    parsed = urlsplit(value)
    if parsed.scheme != "https" or not parsed.netloc:
        return None
    return value


def search_products(query, api_key, min_price=None, max_price=None, sort="price_asc"):
    if not api_key:
        raise GoogleShoppingError(
            "Live search needs a SerpApi key. Add SERPAPI_API_KEY to the project's .env file.",
            503)

    params = {
        "engine": "google_shopping",
        "q": query,
        "api_key": api_key,
        "gl": "in",
        "hl": "en",
        "google_domain": "google.co.in",
    }
    if min_price is not None:
        params["min_price"] = min_price
    if max_price is not None:
        params["max_price"] = max_price
    if sort == "price_asc":
        params["sort_by"] = "1"
    elif sort == "price_desc":
        params["sort_by"] = "2"

    request = Request(
        "https://serpapi.com/search.json?" + urlencode(params),
        headers={"Accept": "application/json"},
    )
    try:
        with urlopen(request, timeout=15) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except HTTPError as error:
        if error.code in (401, 403):
            message = "SerpApi rejected the key. Check SERPAPI_API_KEY in .env."
        else:
            message = f"SerpApi request failed (HTTP {error.code}). Try again later."
        raise GoogleShoppingError(message) from error
    except (URLError, TimeoutError) as error:
        raise GoogleShoppingError("Could not reach SerpApi. Check your internet connection and try again.") from error
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise GoogleShoppingError("SerpApi returned an invalid response. Try again later.") from error

    if not isinstance(payload, dict):
        raise GoogleShoppingError("SerpApi returned an invalid response. Try again later.")
    if payload.get("error"):
        raise GoogleShoppingError(f"SerpApi error: {payload['error']}")
    raw_results = payload.get("shopping_results", [])
    if not isinstance(raw_results, list):
        raise GoogleShoppingError("SerpApi returned an invalid product list.")

    products = []
    for item in raw_results:
        if not isinstance(item, dict):
            continue
        name = item.get("title")
        product_url = _https_url(item.get("product_link"))
        if not isinstance(name, str) or not name.strip() or not product_url:
            continue

        price = _positive_number(item.get("extracted_price"))
        original_price = _positive_number(item.get("extracted_old_price"))
        discount = 0
        if price is not None and original_price is not None and original_price > price:
            discount = round((original_price - price) * 100 / original_price)
        source = item.get("source")
        products.append({
            "id": None,
            "name": name.strip(),
            "brand": source if isinstance(source, str) and source else "Google Shopping",
            "category": "Google Shopping",
            "source": source if isinstance(source, str) else "Google Shopping",
            "price": price,
            "price_display": item.get("price") if isinstance(item.get("price"), str) else None,
            "original_price": original_price,
            "discount": discount,
            "image_url": _https_url(item.get("thumbnail")),
            "product_url": product_url,
            "multiple_sources": bool(item.get("multiple_sources")),
            "rating": item.get("rating"),
            "reviews": item.get("reviews"),
            "delivery": item.get("delivery"),
        })

    if sort == "name":
        products.sort(key=lambda product: product["name"].lower())
    elif sort == "discount":
        products.sort(key=lambda product: product["discount"], reverse=True)
    return products
