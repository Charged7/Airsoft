from django.core.management import call_command
from django.test import SimpleTestCase, TestCase
from django.urls import reverse

from picker.models import Product


class HealthEndpointTests(SimpleTestCase):
    def test_health_endpoint_returns_plain_ok(self):
        response = self.client.get(reverse("health"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.content, b"ok")


class ProductSeedTests(TestCase):
    def test_seed_products_makes_catalog_visible(self):
        call_command("seed_products", verbosity=0)

        response = self.client.get(reverse("catalog"))

        self.assertEqual(response.status_code, 200)
        self.assertTrue(Product.objects.filter(slug="m4-aeg", is_active=True).exists())
        self.assertContains(response, "M4 AEG")
