
from flask import Blueprint, jsonify

from app.auth import staff_required
from app.services import StockService
from app.routes.product_routes import serialize_product


alert_bp = Blueprint("alerts", __name__)


@alert_bp.route("/alerts/low-stock", methods=["GET"])
@staff_required
def get_low_stock_alerts():

    products = StockService.getLowStockProducts()

    return jsonify([
        serialize_product(product)
        for product in products
    ]), 200
