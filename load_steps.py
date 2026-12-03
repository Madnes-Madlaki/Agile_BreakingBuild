"""
Product Steps: loads the BDD data
"""
import requests
from behave import given

HTTP_200_OK = 200
HTTP_201_CREATED = 201
HTTP_204_NO_CONTENT = 204


@given("the following products")
def step_impl(context):
    """Delete all Products and load new ones"""
    rest_endpoint = f"{context.base_url}/products"

    # Delete the existing products
    response = requests.get(rest_endpoint, timeout=30)
    assert response.status_code == HTTP_200_OK
    for product in response.json():
        response = requests.delete(f"{rest_endpoint}/{product['id']}", timeout=30)
        assert response.status_code == HTTP_204_NO_CONTENT

    # Load the products from the Background table
    for row in context.table:
        payload = {
            "name": row["name"],
            "description": row["description"],
            "price": row["price"],
            "available": row["available"] in ["True", "true", "1"],
            "category": row["category"],
        }
        response = requests.post(rest_endpoint, json=payload, timeout=30)
        assert response.status_code == HTTP_201_CREATED
