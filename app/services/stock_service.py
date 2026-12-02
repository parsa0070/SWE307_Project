
from app.models import StockMovement

from app.repositories import (
    ProductRepository,
    StockMovementRepository,
    UserRepository,
    Transaction
)

from app.services.product_service import ProductService


class StockService:

    @staticmethod
    def _recordMovement(product_id, quantity, user_id, movement_type):

        # Validate input
        ProductService.validateInteger(
            product_id, "Product ID", 1
        )

        ProductService.validateInteger(
            quantity, "Quantity", 1
        )

        ProductService.validateInteger(
            user_id, "User ID", 1
        )

        # Find the product
        product = ProductRepository.findById(product_id)

        if product is None:
            raise LookupError("Product not found.")

        # Find the user
        user = UserRepository.findById(user_id)

        if user is None:
            raise LookupError("User not found.")

        # Apply the stock movement
        if movement_type == "IN":

            product.quantity += quantity

        elif movement_type == "OUT":

            if quantity > product.quantity:
                raise ValueError("Insufficient stock.")

            product.quantity -= quantity

        else:
            raise ValueError("Invalid movement type.")

        # Save the updated product
        ProductRepository.save(product)

        # Record the transaction history
        movement = StockMovement(
            product_id=product_id,
            user_id=user_id,
            type=movement_type,
            quantity=quantity
        )

        StockMovementRepository.save(movement)

        # Return the stock operation result
        return {
            "new_quantity": product.quantity,
            "low_stock": product.isLowStock()
        }

    @staticmethod
    def recordDelivery(product_id, quantity, user_id, commit=True):

        if commit:
            with Transaction.atomic():
                return StockService._recordMovement(
                    product_id, quantity, user_id, "IN"
                )

        return StockService._recordMovement(
            product_id, quantity, user_id, "IN"
        )

    @staticmethod
    def recordSale(product_id, quantity, user_id):

        with Transaction.atomic():

            return StockService._recordMovement(
                product_id, quantity, user_id, "OUT"
            )

    @staticmethod
    def getMovements(product_id=None):

        if product_id is None:
            return StockMovementRepository.findAll()

        if ProductRepository.findById(product_id) is None:
            raise LookupError("Product not found.")

        return StockMovementRepository.findByProduct(
            product_id
        )

    @staticmethod
    def getLowStockProducts():

        return ProductRepository.findLowStock()
