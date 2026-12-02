
from datetime import datetime, timezone

from app.extensions import db
from app.models.supplier import Supplier
from app.models.user import User


class PurchaseOrder(db.Model):

    __tablename__ = "purchase_orders"

    order_id = db.Column(
        db.Integer, primary_key=True
    )

    supplier_id = db.Column(
        db.Integer,
        db.ForeignKey("suppliers.supplier_id"),
        nullable=False
    )

    created_by = db.Column(
        db.Integer,
        db.ForeignKey("users.user_id"),
        nullable=False
    )

    status = db.Column(
        db.String(20),
        nullable=False,
        default="Draft"
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    received_at = db.Column(
        db.DateTime(timezone=True),
        nullable=True
    )

    supplier = db.relationship(
        "Supplier", backref="orders"
    )

    creator = db.relationship(
        "User", backref="orders"
    )

    __table_args__ = (
        db.CheckConstraint(
            "status IN "
            "('Draft', 'Sent', 'Received', 'Cancelled')"
        ),
    )

    def send(self):
        if self.status != "Draft":
            raise ValueError("Only draft orders can be sent.")

        self.status = "Sent"

    def receive(self):
        if self.status != "Sent":
            raise ValueError("Only sent orders can be received.")

        self.status = "Received"
        self.received_at = datetime.now(timezone.utc)

    def cancel(self):
        if self.status not in ("Draft", "Sent"):
            raise ValueError("This order cannot be cancelled.")

        self.status = "Cancelled"
