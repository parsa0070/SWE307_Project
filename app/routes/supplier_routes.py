from flask import Blueprint, request, jsonify
from sqlalchemy.exc import IntegrityError

from app.auth import admin_required, staff_required
from app.services import ProductService


supplier_bp = Blueprint("suppliers", __name__)


def serialize_supplier(supplier):

    return {
        "id": supplier.supplier_id,
        "name": supplier.name,
        "email": supplier.email,
        "phone": supplier.phone
    }


@supplier_bp.route("/suppliers", methods=["GET"])
@staff_required
def get_suppliers():

    suppliers = ProductService.getSuppliers()

    return jsonify([
        serialize_supplier(supplier)
        for supplier in suppliers
    ]), 200


@supplier_bp.route("/suppliers", methods=["POST"])
@admin_required
def add_supplier():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "Invalid supplier data."
        }), 400

    try:

        supplier = ProductService.addSupplier(data)

        return jsonify(
            serialize_supplier(supplier)
        ), 201

    except ValueError as error:

        return jsonify({
            "error": str(error)
        }), 400


@supplier_bp.route("/suppliers/<int:supplier_id>", methods=["DELETE"])
@admin_required
def delete_supplier(supplier_id):

    try:

        ProductService.deleteSupplier(supplier_id)

        return jsonify({
            "message": "Supplier deleted successfully."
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
            "error": "Cannot delete a supplier with existing dependencies."
        }), 400
