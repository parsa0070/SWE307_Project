
from flask import Blueprint, jsonify

from app.auth import admin_required
from app.services import ReportService

from app.routes.product_routes import serialize_product
from app.routes.order_routes import serialize_order


report_bp = Blueprint("reports", __name__)


def serialize_movement(movement):

    return {
        "id": movement.movement_id,
        "product_id": movement.product_id,
        "user_id": movement.user_id,
        "type": movement.type,
        "quantity": movement.quantity,
        "created_at": (
            movement.created_at.isoformat()
            if movement.created_at else None
        )
    }


@report_bp.route("/reports/stock", methods=["GET"])
@admin_required
def get_stock_report():

    report = ReportService.getStockReport()

    return jsonify({
        "total_products": report["total_products"],
        "total_units": report["total_units"],
        "inventory_value": report["inventory_value"],
        "low_stock_count": report["low_stock_count"],
        "out_of_stock_count": report["out_of_stock_count"],
        "total_movements": report["total_movements"],
        "total_stock_in": report["total_stock_in"],
        "total_stock_out": report["total_stock_out"],
        "total_orders": report["total_orders"],
        "order_summary": report["order_summary"],

        "products": [
            serialize_product(product)
            for product in report["products"]
        ],

        "low_stock_products": [
            serialize_product(product)
            for product in report["low_stock_products"]
        ],

        "movements": [
            serialize_movement(movement)
            for movement in report["movements"]
        ],

        "orders": [
            serialize_order(order)
            for order in report["orders"]
        ]

    }), 200
