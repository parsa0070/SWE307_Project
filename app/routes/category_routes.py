from flask import Blueprint, request, jsonify
from sqlalchemy.exc import IntegrityError

from app.auth import admin_required, staff_required
from app.services import ProductService


category_bp = Blueprint("categories", __name__)


def serialize_category(category):

    return {
        "id": category.category_id,
        "name": category.name
    }


@category_bp.route("/categories", methods=["GET"])
@staff_required
def get_categories():

    categories = ProductService.getCategories()

    return jsonify([
        serialize_category(category)
        for category in categories
    ]), 200


@category_bp.route("/categories", methods=["POST"])
@admin_required
def add_category():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "Invalid category data."
        }), 400

    try:

        category = ProductService.addCategory(data)

        return jsonify(
            serialize_category(category)
        ), 201

    except ValueError as error:

        return jsonify({
            "error": str(error)
        }), 400


@category_bp.route("/categories/<int:category_id>", methods=["DELETE"])
@admin_required
def delete_category(category_id):

    try:

        ProductService.deleteCategory(category_id)

        return jsonify({
            "message": "Category deleted successfully."
        }), 200

    except LookupError as error:

        return jsonify({
            "error": str(error)
        }), 404

    except ValueError as error:

        return jsonify({
            "error": str(error)
        }), 400

    except IntegrityError:

        return jsonify({
            "error": "Cannot delete a category with existing dependencies."
        }), 400
