
from app.extensions import db
from app.models import StockMovement


class StockMovementRepository:

    @staticmethod
    def findAll():
        return db.session.scalars(
            db.select(StockMovement).order_by(
                StockMovement.movement_id
            )
        ).all()

    @staticmethod
    def findById(movement_id):
        return db.session.get(
            StockMovement, movement_id
        )

    @staticmethod
    def findByProduct(product_id):
        return db.session.scalars(
            db.select(StockMovement).where(
                StockMovement.product_id == product_id
            ).order_by(StockMovement.movement_id)
        ).all()

    @staticmethod
    def save(movement):
        db.session.add(movement)
        db.session.flush()
        return movement
