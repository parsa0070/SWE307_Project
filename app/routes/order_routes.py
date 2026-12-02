
from flask import Blueprint, request, jsonify
from flask_login import current_user

from app.auth import admin_required
from app.services import OrderService


order_bp = Blueprint("orders", __name__)


def serialize_order_item(item):

    return {
        "id": item.item_id,
        "product_id": item.product_id,
        "quantity": item.quantity,
        "unit_cost": float(item.unit_cost),
        "subtotal": float(
            item.quantity * item.unit_cost
        )
    }


def serialize_order(order):

    items = OrderService.getOrderItems(
        order.order_id
    )

    return {
        "id": order.order_id,
        "supplier_id": order.supplier_id,
        "created_by": order.created_by,
        "status": order.status,
        "created_at": (
            order.created_at.isoformat()
            if order.created_at else None
        ),
        "received_at": (
            order.received_at.isoformat()
            if order.received_at else None
        ),
        "items": [
            serialize_order_item(item)
            for item in items
        ],
        "total": float(
            sum(
                item.quantity * item.unit_cost
                for item in items
            )
        )
    }


@order_bp.route("/orders", methods=["GET"])
@admin_required
def get_orders():

    orders = OrderService.getOrders()

    return jsonify([
        serialize_order(order)
        for order in orders
    ]), 200


@order_bp.route("/orders", methods=["POST"])
@admin_required
def create_order():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):

        return jsonify({
            "error": "Invalid order data."
        }), 400

    try:

        order = OrderService.createOrder(
            data,
            current_user.user_id
        )

        return jsonify(
            serialize_order(order)
        ), 201

    except ValueError as error:

        return jsonify({
            "error": str(error)
        }), 400

    except LookupError as error:

        return jsonify({
            "error": str(error)
        }), 404


@order_bp.route(
    "/orders/<int:order_id>/status",
    methods=["PUT"]
)
@admin_required
def update_order_status(order_id):

    data = request.get_json(silent=True)

    if not isinstance(data, dict):

        return jsonify({
            "error": "Invalid status data."
        }), 400

    try:

        order = OrderService.updateStatus(
            order_id,
            data.get("status")
        )

        return jsonify(
            serialize_order(order)
        ), 200

    except ValueError as error:

        return jsonify({
            "error": str(error)
        }), 400

    except LookupError as error:

        return jsonify({
            "error": str(error)
        }), 404


@order_bp.route(
    "/orders/<int:order_id>/receive",
    methods=["POST"]
)
@admin_required
def receive_order(order_id):

    try:

        order = OrderService.receiveOrder(
            order_id,
            current_user.user_id
        )

        return jsonify(
            serialize_order(order)
        ), 200

    except ValueError as error:

        return jsonify({
            "error": str(error)
        }), 400

    except LookupError as error:

        return jsonify({
            "error": str(error)
        }), 404
