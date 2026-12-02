
from flask import Blueprint, request, jsonify
from flask_login import current_user

from app.auth import staff_required
from app.services import StockService


stock_bp = Blueprint("stock", __name__)


@stock_bp.route("/stock/in", methods=["POST"])
@staff_required
def record_delivery():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):

        return jsonify({
            "error": "Invalid stock data."
        }), 400

    try:

        result = StockService.recordDelivery(
            product_id=data.get("product_id"),
            quantity=data.get("quantity"),
            user_id=current_user.user_id
        )

        return jsonify(result), 200

    except ValueError as error:

        return jsonify({
            "error": str(error)
        }), 400

    except LookupError as error:

        return jsonify({
            "error": str(error)
        }), 404


@stock_bp.route("/stock/out", methods=["POST"])
@staff_required
def record_sale():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):

        return jsonify({
            "error": "Invalid stock data."
        }), 400

    try:

        result = StockService.recordSale(
            product_id=data.get("product_id"),
            quantity=data.get("quantity"),
            user_id=current_user.user_id
        )

        return jsonify(result), 200

    except ValueError as error:

        return jsonify({
            "error": str(error)
        }), 400

    except LookupError as error:

        return jsonify({
            "error": str(error)
        }), 404
