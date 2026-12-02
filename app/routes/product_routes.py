
from flask import Blueprint, request, jsonify

from app.auth import admin_required, staff_required
from app.services import ProductService


product_bp = Blueprint("products", __name__)


def serialize_product(product):

    return {
        "id": product.product_id,
        "name": product.name,
        "sku": product.sku,
        "category_id": product.category_id,
        "supplier_id": product.supplier_id,
        "unit_price": float(product.unit_price),
        "quantity": product.quantity,
        "reorder_level": product.reorder_level,
        "low_stock": product.isLowStock()
    }


@product_bp.route("/products", methods=["GET"])
@staff_required
def get_products():

    search = request.args.get("search")

    products = ProductService.getProducts(search)

    return jsonify([
        serialize_product(product)
        for product in products
    ]), 200


@product_bp.route("/products", methods=["POST"])
@admin_required
def add_product():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "Invalid product data."
        }), 400

    try:

        product = ProductService.addProduct(data)

        return jsonify(
            serialize_product(product)
        ), 201

    except ValueError as error:

        return jsonify({
            "error": str(error)
        }), 400

    except LookupError as error:

        return jsonify({
            "error": str(error)
        }), 404


@product_bp.route(
    "/products/<int:product_id>",
    methods=["PUT"]
)
@admin_required
def update_product(product_id):

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "Invalid product data."
        }), 400

    try:

        product = ProductService.updateProduct(
            product_id, data
        )

        return jsonify(
            serialize_product(product)
        ), 200

    except ValueError as error:

        return jsonify({
            "error": str(error)
        }), 400

    except LookupError as error:

        return jsonify({
            "error": str(error)
        }), 404


@product_bp.route(
    "/products/<int:product_id>",
    methods=["DELETE"]
)
@admin_required
def delete_product(product_id):

    try:

        ProductService.deleteProduct(product_id)

        return jsonify({
            "message": "Product deleted successfully."
        }), 200

    except ValueError as error:

        return jsonify({
            "error": str(error)
        }), 400

    except LookupError as error:

        return jsonify({
            "error": str(error)
        }), 404
