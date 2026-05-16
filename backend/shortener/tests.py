import json

from django.core.cache import cache
from django.test import Client, TestCase

from .models import ShortURL


class ShortenerTests(TestCase):
    def setUp(self):
        cache.clear()
        self.client = Client()

    def test_shorten_creates_alias(self):
        response = self.client.post(
            "/api/shorten/",
            data=json.dumps({"url": "https://example.com/some/long/path"}),
            content_type="application/json",
            REMOTE_ADDR="127.0.0.1",
        )

        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertIn("alias", body)
        self.assertEqual(len(body["alias"]), 6)
        self.assertTrue(ShortURL.objects.filter(alias=body["alias"]).exists())

    def test_rate_limit_blocks_after_five_requests(self):
        for _ in range(5):
            response = self.client.post(
                "/api/shorten/",
                data=json.dumps({"url": "https://example.com"}),
                content_type="application/json",
                REMOTE_ADDR="10.0.0.1",
            )
            self.assertEqual(response.status_code, 200)

        response = self.client.post(
            "/api/shorten/",
            data=json.dumps({"url": "https://example.com"}),
            content_type="application/json",
            REMOTE_ADDR="10.0.0.1",
        )
        self.assertEqual(response.status_code, 429)
        body = response.json()
        self.assertIn("retry_after", body)
        self.assertGreaterEqual(int(body["retry_after"]), 0)

    def test_shorten_rejects_invalid_url(self):
        response = self.client.post(
            "/api/shorten/",
            data=json.dumps({"url": "hcvsfhs"}),
            content_type="application/json",
            REMOTE_ADDR="127.0.0.1",
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json().get("error"), "Invalid URL")
