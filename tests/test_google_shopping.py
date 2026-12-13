import json
from io import BytesIO
from unittest import TestCase
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

from integrations.google_shopping import GoogleShoppingError, search_products


class GoogleShoppingTest(TestCase):
    @patch("integrations.google_shopping.urlopen")
    def test_maps_live_products_and_india_search_parameters(self, urlopen):
        response = BytesIO(json.dumps({
            "shopping_results": [{
                "title": "Wireless Headphones",
                "product_link": "https://www.google.com/search?q=headphones",
                "source": "Example Store",
                "price": "₹4,999",
                "extracted_price": 4999,
                "extracted_old_price": 5999,
                "thumbnail": "https://example.com/headphones.jpg",
                "multiple_sources": True,
            }]
        }).encode())
        urlopen.return_value.__enter__.return_value = response

        products = search_products("wireless headphones", "test-key", sort="price_asc")

        self.assertEqual(len(products), 1)
        self.assertEqual(products[0]["name"], "Wireless Headphones")
        self.assertEqual(products[0]["price"], 4999)
        self.assertEqual(products[0]["discount"], 17)
        self.assertEqual(products[0]["product_url"], "https://www.google.com/search?q=headphones")
        request = urlopen.call_args.args[0]
        params = parse_qs(urlsplit(request.full_url).query)
        self.assertEqual(params["q"], ["wireless headphones"])
        self.assertEqual(params["gl"], ["in"])
        self.assertEqual(params["engine"], ["google_shopping"])

    def test_rejects_missing_api_key(self):
        with self.assertRaisesRegex(GoogleShoppingError, "SERPAPI_API_KEY"):
            search_products("headphones", "")
