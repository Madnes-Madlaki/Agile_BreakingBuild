"""
Product Store Service Routes
"""
from flask import jsonify, request, abort, url_for
from service.models import Product, Category
from service.common import status
from . import app


@app.route("/health")
def healthcheck():
    """Let them know our heart is still beating"""
    return jsonify(status=200, message="OK"), status.HTTP_200_OK


@app.route("/")
def index():
    """Base URL for our service"""
    return app.send_static_file("index.html")


def check_content_type(content_type):
    """Checks that the media type is correct"""
    if request.headers.get("Content-Type") != content_type:
        abort(
            status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            f"Content-Type must be {content_type}",
        )


def get_product_or_404(product_id):
    """Returns a Product or aborts with 404"""
    product = Product.find(product_id)
    if not product:
        abort(status.HTTP_404_NOT_FOUND, f"Product with id '{product_id}' was not found.")
    return product


# CREATE
@app.route("/products", methods=["POST"])
def create_products():
    """Creates a Product"""
    check_content_type("application/json")
    product = Product()
    product.deserialize(request.get_json())
    product.create()
    location_url = url_for("get_products", product_id=product.id, _external=True)
    return jsonify(product.serialize()), status.HTTP_201_CREATED, {"Location": location_url}


# LIST ALL / BY NAME / BY CATEGORY / BY AVAILABILITY
@app.route("/products", methods=["GET"])
def list_products():
    """Lists Products, optionally filtered"""
    name = request.args.get("name")
    category = request.args.get("category")
    available = request.args.get("available")

    if name:
        app.logger.info("Find by name: %s", name)
        products = Product.find_by_name(name)
    elif category:
        app.logger.info("Find by category: %s", category)
        category_value = Category.__members__.get(category.upper())
        if category_value is None:
            abort(status.HTTP_400_BAD_REQUEST, f"Invalid category: {category}")
        products = Product.find_by_category(category_value)
    elif available:
        app.logger.info("Find by availability: %s", available)
        available_value = available.lower() in ["true", "yes", "1"]
        products = Product.find_by_availability(available_value)
    else:
        app.logger.info("List all products")
        products = Product.all()

    results = [product.serialize() for product in products]
    return jsonify(results), status.HTTP_200_OK


# READ
@app.route("/products/<int:product_id>", methods=["GET"])
def get_products(product_id):
    """Reads a Product"""
    product = get_product_or_404(product_id)
    return jsonify(product.serialize()), status.HTTP_200_OK


# UPDATE
@app.route("/products/<int:product_id>", methods=["PUT"])
def update_products(product_id):
    """Updates a Product"""
    check_content_type("application/json")
    product = get_product_or_404(product_id)
    product.deserialize(request.get_json())
    product.id = product_id
    product.update()
    return jsonify(product.serialize()), status.HTTP_200_OK


# DELETE
@app.route("/products/<int:product_id>", methods=["DELETE"])
def delete_products(product_id):
    """Deletes a Product"""
    product = get_product_or_404(product_id)
    product.delete()
    return "", status.HTTP_204_NO_CONTENT
