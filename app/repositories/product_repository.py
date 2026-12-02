
from sqlalchemy import or_

from app.extensions import db
from app.models import Product


class ProductRepository:

    @staticmethod
    def findAll(search=None):

        statement = db.select(Product)

        if search:
            pattern = f"%{search}%"

            statement = statement.where(
                or_(
                    Product.name.ilike(pattern),
                    Product.sku.ilike(pattern)
                )
            )

        statement = statement.order_by(
            Product.product_id
        )

        return db.session.scalars(statement).all()

    @staticmethod
    def findById(product_id):
        return db.session.get(Product, product_id)

    @staticmethod
    def findBySku(sku):
        return db.session.scalar(
            db.select(Product).where(
                Product.sku == sku
            )
        )

    @staticmethod
    def findLowStock():
        return db.session.scalars(
            db.select(Product).where(
                Product.quantity <= Product.reorder_level
            ).order_by(Product.product_id)
        ).all()

    @staticmethod
    def save(product):
        db.session.add(product)
        db.session.flush()
        return product

    @staticmethod
    def delete(product):
        db.session.delete(product)
        db.session.flush()
