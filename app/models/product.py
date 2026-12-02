
from app.extensions import db
from app.models.category import Category
from app.models.supplier import Supplier


class Product(db.Model):

    __tablename__ = "products"

    product_id = db.Column(
        db.Integer, primary_key=True
    )

    name = db.Column(
        db.String(150), nullable=False
    )

    sku = db.Column(
        db.String(50), unique=True, nullable=False
    )

    category_id = db.Column(
        db.Integer,
        db.ForeignKey("categories.category_id"),
        nullable=False
    )

    supplier_id = db.Column(
        db.Integer,
        db.ForeignKey("suppliers.supplier_id"),
        nullable=False
    )

    unit_price = db.Column(
        db.Numeric(10, 2), nullable=False
    )

    quantity = db.Column(
        db.Integer, nullable=False, default=0
    )

    reorder_level = db.Column(
        db.Integer, nullable=False, default=0
    )

    category = db.relationship(
        "Category", backref="products"
    )

    supplier = db.relationship(
        "Supplier", backref="products"
    )

    __table_args__ = (
        db.CheckConstraint("quantity >= 0"),
        db.CheckConstraint("reorder_level >= 0"),
        db.CheckConstraint("unit_price >= 0"),
    )

    def isLowStock(self):
        return self.quantity <= self.reorder_level

    @property
    def low_stock(self):
        return self.isLowStock()
