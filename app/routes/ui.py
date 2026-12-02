
from functools import wraps

from flask import (
    Blueprint,
    render_template,
    redirect,
    url_for,
    abort
)

from flask_login import current_user

from app.services import OrderService


ui_bp = Blueprint(
    "ui",
    __name__,
    url_prefix="/ui"
)


def ui_role_required(*allowed_roles):

    def decorator(function):

        @wraps(function)
        def wrapper(*args, **kwargs):

            if not current_user.is_authenticated:

                return redirect(
                    url_for("ui.login_page")
                )

            if current_user.role not in allowed_roles:

                return render_template(
                    "ui_placeholder.html",
                    title="Permission Denied",
                    description=(
                        "You do not have permission "
                        "to access this page."
                    )
                ), 403

            return function(*args, **kwargs)

        return wrapper

    return decorator


ui_admin_required = ui_role_required("admin")

ui_staff_required = ui_role_required(
    "admin", "staff"
)


@ui_bp.route("/login")
def login_page():

    if current_user.is_authenticated:

        return redirect(
            url_for("ui.dashboard_page")
        )

    return render_template(
        "ui_placeholder.html",
        title="Login",
        description="StockSense authentication page."
    )


@ui_bp.route("/dashboard")
@ui_staff_required
def dashboard_page():

    return render_template(
        "ui_placeholder.html",
        title="Dashboard",
        description="StockSense inventory dashboard."
    )


@ui_bp.route("/products")
@ui_staff_required
def products_page():

    return render_template(
        "ui_placeholder.html",
        title="Products",
        description="View and manage inventory products."
    )


@ui_bp.route("/stock")
@ui_staff_required
def stock_page():

    return render_template(
        "ui_placeholder.html",
        title="Stock Management",
        description="Record deliveries and sales."
    )


@ui_bp.route("/alerts")
@ui_staff_required
def alerts_page():

    return render_template(
        "ui_placeholder.html",
        title="Low-Stock Alerts",
        description="View products requiring restocking."
    )


@ui_bp.route("/suppliers")
@ui_staff_required
def suppliers_page():

    return render_template(
        "ui_placeholder.html",
        title="Suppliers",
        description="View and manage supplier information."
    )


@ui_bp.route("/orders")
@ui_admin_required
def orders_page():

    return render_template(
        "ui_placeholder.html",
        title="Purchase Orders",
        description="View and manage purchase orders."
    )


@ui_bp.route("/orders/new")
@ui_admin_required
def new_order_page():

    return render_template(
        "ui_placeholder.html",
        title="New Purchase Order",
        description="Create a supplier purchase order."
    )


@ui_bp.route("/orders/<int:order_id>")
@ui_admin_required
def order_detail_page(order_id):

    try:

        order = OrderService.getOrderById(order_id)

    except LookupError:

        abort(404)

    return render_template(
        "ui_placeholder.html",
        title=f"Purchase Order #{order_id}",
        description="View purchase order details.",
        order=order
    )


@ui_bp.route("/report")
@ui_admin_required
def report_page():

    return render_template(
        "ui_placeholder.html",
        title="Stock Report",
        description="View inventory and order reports."
    )
