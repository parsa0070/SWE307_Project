
from app.extensions import db
from app.models.purchase_order import PurchaseOrder
from app.models.product import Product


class PurchaseOrderItem(db.Model):

    __tablename__ = "purchase_order_items"

    item_id = db.Column(
        db.Integer, primary_key=True
    )

    order_id = db.Column(
        db.Integer,
        db.ForeignKey("purchase_orders.order_id"),
        nullable=False
    )

    product_id = db.Column(
        db.Integer,
        db.ForeignKey("products.product_id"),
        nullable=False
    )

    quantity = db.Column(
        db.Integer, nullable=False
    )

    unit_cost = db.Column(
        db.Numeric(10, 2), nullable=False
    )

    order = db.relationship(
        "PurchaseOrder",
        backref=db.backref(
            "items", cascade="all, delete-orphan"
        )
    )

    product = db.relationship(
        "Product", backref="order_items"
    )

    __table_args__ = (
        db.CheckConstraint("quantity > 0"),
        db.CheckConstraint("unit_cost >= 0"),
        db.UniqueConstraint("order_id", "product_id"),
    )
