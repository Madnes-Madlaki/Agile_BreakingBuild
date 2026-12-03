"""
Product API Service Test Suite
"""
import os
import logging
from decimal import Decimal
from unittest import TestCase
from urllib.parse import quote_plus
from service import app
from service.common import status
from service.models import db, init_db, Product
from tests.factories import ProductFactory

DATABASE_URI = os.getenv(
    "DATABASE_URI", "postgresql://postgres:postgres@localhost:5432/postgres"
)
BASE_URL = "/products"


class TestProductRoutes(TestCase):
    """Product Service tests"""

    @classmethod
    def setUpClass(cls):
        app.config["TESTING"] = True
        app.config["DEBUG"] = False
        app.config["SQLALCHEMY_DATABASE_URI"] = DATABASE_URI
        app.logger.setLevel(logging.CRITICAL)
        init_db(app)

    @classmethod
    def tearDownClass(cls):
        db.session.close()

    def setUp(self):
        self.client = app.test_client()
        db.session.query(Product).delete()
        db.session.commit()

    def tearDown(self):
        db.session.remove()

    def _create_products(self, count=1):
        """Creates products through the API"""
        products = []
        for _ in range(count):
            product = ProductFactory()
            response = self.client.post(BASE_URL, json=product.serialize())
            self.assertEqual(response.status_code, status.HTTP_201_CREATED)
            product.id = response.get_json()["id"]
            products.append(product)
        return products

    # READ
    def test_get_product(self):
        """It should Read a Product"""
        product = self._create_products()[0]
        response = self.client.get(f"{BASE_URL}/{product.id}")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        data = response.get_json()
        self.assertEqual(data["name"], product.name)
        self.assertEqual(data["description"], product.description)
        self.assertEqual(Decimal(data["price"]), product.price)

    def test_get_product_not_found(self):
        """It should not Read a missing Product"""
        response = self.client.get(f"{BASE_URL}/0")
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertIn("was not found", response.get_json()["message"])

    # UPDATE
    def test_update_product(self):
        """It should Update a Product"""
        product = self._create_products()[0]
        data = product.serialize()
        data["description"] = "Updated description"
        response = self.client.put(f"{BASE_URL}/{product.id}", json=data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.get_json()["description"], "Updated description")

    def test_update_product_not_found(self):
        """It should not Update a missing Product"""
        response = self.client.put(f"{BASE_URL}/0", json=ProductFactory().serialize())
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    # DELETE
    def test_delete_product(self):
        """It should Delete a Product"""
        products = self._create_products(5)
        response = self.client.delete(f"{BASE_URL}/{products[0].id}")
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(len(response.data), 0)
        response = self.client.get(f"{BASE_URL}/{products[0].id}")
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(len(self.client.get(BASE_URL).get_json()), 4)

    def test_delete_product_not_found(self):
        """It should not Delete a missing Product"""
        response = self.client.delete(f"{BASE_URL}/0")
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    # LIST ALL
    def test_list_all_products(self):
        """It should List all Products"""
        self._create_products(5)
        response = self.client.get(BASE_URL)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.get_json()), 5)

    # LIST BY NAME
    def test_list_by_name(self):
        """It should List Products by Name"""
        products = self._create_products(5)
        name = products[0].name
        count = len([p for p in products if p.name == name])
        response = self.client.get(BASE_URL, query_string=f"name={quote_plus(name)}")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        data = response.get_json()
        self.assertEqual(len(data), count)
        for item in data:
            self.assertEqual(item["name"], name)

    # LIST BY CATEGORY
    def test_list_by_category(self):
        """It should List Products by Category"""
        products = self._create_products(10)
        category = products[0].category
        count = len([p for p in products if p.category == category])
        response = self.client.get(BASE_URL, query_string=f"category={category.name}")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        data = response.get_json()
        self.assertEqual(len(data), count)
        for item in data:
            self.assertEqual(item["category"], category.name)

    def test_list_by_invalid_category(self):
        """It should reject an invalid Category"""
        response = self.client.get(BASE_URL, query_string="category=INVALID")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    # LIST BY AVAILABILITY
    def test_list_by_availability(self):
        """It should List Products by Availability"""
        products = self._create_products(10)
        for available in (True, False):
            count = len([p for p in products if p.available == available])
            response = self.client.get(BASE_URL, query_string=f"available={available}")
            self.assertEqual(response.status_code, status.HTTP_200_OK)
            data = response.get_json()
            self.assertEqual(len(data), count)
            for item in data:
                self.assertEqual(item["available"], available)
