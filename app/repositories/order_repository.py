
from app.extensions import db
from app.models import PurchaseOrder, PurchaseOrderItem


class OrderRepository:

    @staticmethod
    def findAll():
        return db.session.scalars(
            db.select(PurchaseOrder).order_by(
                PurchaseOrder.order_id
            )
        ).all()

    @staticmethod
    def findById(order_id):
        return db.session.get(
            PurchaseOrder, order_id
        )

    @staticmethod
    def findByStatus(status):
        return db.session.scalars(
            db.select(PurchaseOrder).where(
                PurchaseOrder.status == status
            )
        ).all()

    @staticmethod
    def save(order):
        db.session.add(order)
        db.session.flush()
        return order

    @staticmethod
    def saveItem(item):
        db.session.add(item)
        db.session.flush()
        return item

    @staticmethod
    def findItems(order_id):
        return db.session.scalars(
            db.select(PurchaseOrderItem).where(
                PurchaseOrderItem.order_id == order_id
            ).order_by(PurchaseOrderItem.item_id)
        ).all()
