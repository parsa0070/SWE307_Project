
from decimal import Decimal

from app.services.product_service import ProductService
from app.services.stock_service import StockService
from app.services.order_service import OrderService


class ReportService:

    @staticmethod
    def getStockReport():

        products = ProductService.getProducts()
        movements = StockService.getMovements()
        orders = OrderService.getOrders()

        low_stock_products = [
            product for product in products
            if product.isLowStock()
        ]

        out_of_stock_products = [
            product for product in products
            if product.quantity == 0
        ]

        total_units = sum(
            product.quantity
            for product in products
        )

        inventory_value = sum(
            (
                product.quantity * product.unit_price
                for product in products
            ),
            Decimal("0.00")
        )

        total_stock_in = sum(
            movement.quantity
            for movement in movements
            if movement.type == "IN"
        )

        total_stock_out = sum(
            movement.quantity
            for movement in movements
            if movement.type == "OUT"
        )

        order_summary = {
            "Draft": 0,
            "Sent": 0,
            "Received": 0,
            "Cancelled": 0
        }

        for order in orders:

            order_summary[order.status] += 1

        return {
            "total_products": len(products),
            "total_units": total_units,
            "inventory_value": float(inventory_value),
            "low_stock_count": len(low_stock_products),
            "out_of_stock_count": len(
                out_of_stock_products
            ),
            "total_movements": len(movements),
            "total_stock_in": total_stock_in,
            "total_stock_out": total_stock_out,
            "total_orders": len(orders),
            "order_summary": order_summary,
            "products": products,
            "low_stock_products": low_stock_products,
            "movements": movements,
            "orders": orders
        }
