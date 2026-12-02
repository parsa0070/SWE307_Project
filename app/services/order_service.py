
from app.models import PurchaseOrder, PurchaseOrderItem

from app.repositories import (
    OrderRepository,
    ProductRepository,
    CatalogRepository,
    UserRepository,
    Transaction
)

from app.services.product_service import ProductService
from app.services.stock_service import StockService


class OrderService:

    @staticmethod
    def getOrders():
        return OrderRepository.findAll()

    @staticmethod
    def getOrderById(order_id):

        order = OrderRepository.findById(order_id)

        if order is None:
            raise LookupError("Order not found.")

        return order

    @staticmethod
    def createOrder(data, user_id):

        if not isinstance(data, dict):
            raise ValueError("Invalid order data.")

        supplier_id = ProductService.validateInteger(
            data.get("supplier_id"), "Supplier ID", 1
        )

        user_id = ProductService.validateInteger(
            user_id, "User ID", 1
        )

        items = data.get("items")

        if not isinstance(items, list) or not items:
            raise ValueError("Order must contain at least one item.")

        with Transaction.atomic():

            supplier = CatalogRepository.findSupplierById(
                supplier_id
            )

            if supplier is None:
                raise LookupError("Supplier not found.")

            user = UserRepository.findById(user_id)

            if user is None:
                raise LookupError("User not found.")

            order = PurchaseOrder(
                supplier_id=supplier_id,
                created_by=user_id,
                status="Draft"
            )

            OrderRepository.save(order)

            seen_products = set()

            for data_item in items:

                if not isinstance(data_item, dict):
                    raise ValueError("Invalid order item.")

                product_id = ProductService.validateInteger(
                    data_item.get("product_id"),
                    "Product ID", 1
                )

                quantity = ProductService.validateInteger(
                    data_item.get("quantity"),
                    "Quantity", 1
                )

                unit_cost = ProductService.validatePrice(
                    data_item.get("unit_cost")
                )

                product = ProductRepository.findById(
                    product_id
                )

                if product is None:
                    raise LookupError("Product not found.")

                if product.supplier_id != supplier_id:
                    raise ValueError(
                        "Product does not belong to this supplier."
                    )

                if product_id in seen_products:
                    raise ValueError(
                        "Duplicate product in order."
                    )

                seen_products.add(product_id)

                item = PurchaseOrderItem(
                    order_id=order.order_id,
                    product_id=product_id,
                    quantity=quantity,
                    unit_cost=unit_cost
                )

                OrderRepository.saveItem(item)

        return order

    @staticmethod
    def updateStatus(order_id, status):

        with Transaction.atomic():

            order = OrderService.getOrderById(order_id)

            if status == "Sent":
                order.send()

            elif status == "Cancelled":
                order.cancel()

            else:
                raise ValueError(
                    "Status must be Sent or Cancelled."
                )

            OrderRepository.save(order)

        return order

    @staticmethod
    def receiveOrder(order_id, user_id):

        with Transaction.atomic():

            order = OrderService.getOrderById(order_id)

            if order.status != "Sent":
                raise ValueError(
                    "Only sent orders can be received."
                )

            user_id = ProductService.validateInteger(
                user_id, "User ID", 1
            )

            user = UserRepository.findById(user_id)

            if user is None:
                raise LookupError("User not found.")

            items = OrderRepository.findItems(order_id)

            if not items:
                raise ValueError("Order contains no items.")

            # Update stock for every order item.
            # Do not commit individual deliveries.
            for item in items:

                StockService.recordDelivery(
                    product_id=item.product_id,
                    quantity=item.quantity,
                    user_id=user_id,
                    commit=False
                )

            # Mark the order as received.
            order.receive()

            OrderRepository.save(order)

        return order

    @staticmethod
    def getOrderItems(order_id):

        OrderService.getOrderById(order_id)

        return OrderRepository.findItems(order_id)

    @staticmethod
    def getOrderTotal(order_id):

        items = OrderService.getOrderItems(order_id)

        return sum(
            item.quantity * item.unit_cost
            for item in items
        )
