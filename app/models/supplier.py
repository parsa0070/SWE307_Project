
from app.extensions import db


class Supplier(db.Model):

    __tablename__ = "suppliers"

    supplier_id = db.Column(
        db.Integer, primary_key=True
    )

    name = db.Column(
        db.String(100), nullable=False
    )

    email = db.Column(db.String(120))

    phone = db.Column(db.String(30))
