
from datetime import datetime, timezone

from app.extensions import db
from app.models.product import Product
from app.models.user import User


class StockMovement(db.Model):

    __tablename__ = "stock_movements"

    movement_id = db.Column(
        db.Integer, primary_key=True
    )

    product_id = db.Column(
        db.Integer,
        db.ForeignKey("products.product_id"),
        nullable=False
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.user_id"),
        nullable=False
    )

    type = db.Column(
        db.String(10), nullable=False
    )

    quantity = db.Column(
        db.Integer, nullable=False
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    product = db.relationship(
        "Product", backref="movements"
    )

    user = db.relationship(
        "User", backref="movements"
    )

    __table_args__ = (
        db.CheckConstraint("quantity > 0"),
        db.CheckConstraint("type IN ('IN', 'OUT')"),
    )
