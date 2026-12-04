
from decimal import Decimal, InvalidOperation

from app.models import Product, Category, Supplier

from app.repositories import (
    ProductRepository,
    CatalogRepository,
    StockMovementRepository,
    Transaction
)


class ProductService:

    @staticmethod
    def getProducts(search=None):
        return ProductRepository.findAll(search)

    @staticmethod
    def getProductById(product_id):

        product = ProductRepository.findById(product_id)

        if product is None:
            raise LookupError("Product not found.")

        return product

    @staticmethod
    def getLowStockProducts():
        return ProductRepository.findLowStock()

    @staticmethod
    def validateText(value, field, max_length):

        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{field} is required.")

        value = value.strip()

        if len(value) > max_length:
            raise ValueError(f"{field} is too long.")

        return value

    @staticmethod
    def validateInteger(value, field, minimum=0):

        if type(value) is not int or value < minimum:
            raise ValueError(
                f"{field} must be an integer >= {minimum}."
            )

        return value

    @staticmethod
    def validatePrice(value):

        try:
            price = Decimal(str(value))

            if not price.is_finite():
                raise ValueError("Invalid unit price.")

            if price < 0 or price > Decimal("99999999.99"):
                raise ValueError("Invalid unit price.")

            if price != price.quantize(Decimal("0.01")):
                raise ValueError(
                    "Price must have at most two decimal places."
                )

        except (InvalidOperation, TypeError):
            raise ValueError("Invalid unit price.")

        return price

    @staticmethod
    def validateReferences(category_id, supplier_id):

        ProductService.validateInteger(
            category_id, "Category ID", 1
        )

        ProductService.validateInteger(
            supplier_id, "Supplier ID", 1
        )

        if CatalogRepository.findCategoryById(category_id) is None:
            raise LookupError("Category not found.")

        if CatalogRepository.findSupplierById(supplier_id) is None:
            raise LookupError("Supplier not found.")

    @staticmethod
    def addProduct(data):

        if not isinstance(data, dict):
            raise ValueError("Invalid product data.")

        name = ProductService.validateText(
            data.get("name"), "Name", 150
        )

        sku = ProductService.validateText(
            data.get("sku"), "SKU", 50
        )

        category_id = data.get("category_id")
        supplier_id = data.get("supplier_id")

        price = ProductService.validatePrice(
            data.get("unit_price")
        )

        quantity = ProductService.validateInteger(
            data.get("quantity", 0), "Quantity"
        )

        reorder_level = ProductService.validateInteger(
            data.get("reorder_level", 0), "Reorder level"
        )

        with Transaction.atomic():

            ProductService.validateReferences(
                category_id, supplier_id
            )

            if ProductRepository.findBySku(sku) is not None:
                raise ValueError("SKU already exists.")

            product = Product(
                name=name,
                sku=sku,
                category_id=category_id,
                supplier_id=supplier_id,
                unit_price=price,
                quantity=quantity,
                reorder_level=reorder_level
            )

            ProductRepository.save(product)

        return product

    @staticmethod
    def updateProduct(product_id, data):

        if not isinstance(data, dict):
            raise ValueError("Invalid product data.")

        with Transaction.atomic():

            product = ProductService.getProductById(product_id)

            name = ProductService.validateText(
                data.get("name", product.name),
                "Name", 150
            )

            sku = ProductService.validateText(
                data.get("sku", product.sku),
                "SKU", 50
            )

            category_id = data.get(
                "category_id", product.category_id
            )

            supplier_id = data.get(
                "supplier_id", product.supplier_id
            )

            price = ProductService.validatePrice(
                data.get("unit_price", product.unit_price)
            )

            reorder_level = ProductService.validateInteger(
                data.get("reorder_level", product.reorder_level),
                "Reorder level"
            )

            ProductService.validateReferences(
                category_id, supplier_id
            )

            existing = ProductRepository.findBySku(sku)

            if existing is not None:
                if existing.product_id != product_id:
                    raise ValueError("SKU already exists.")

            # Stock changes must go through StockService.
            if "quantity" in data:
                raise ValueError(
                    "Use stock operations to change quantity."
                )

            product.name = name
            product.sku = sku
            product.category_id = category_id
            product.supplier_id = supplier_id
            product.unit_price = price
            product.reorder_level = reorder_level

            ProductRepository.save(product)

        return product

    @staticmethod
    def deleteProduct(product_id):

        with Transaction.atomic():

            product = ProductService.getProductById(product_id)

            movements = StockMovementRepository.findByProduct(
                product_id
            )

            if movements or product.order_items:
                raise ValueError(
                    "Cannot delete a product with transaction history."
                )

            ProductRepository.delete(product)

    @staticmethod
    def getCategories():
        return CatalogRepository.findCategories()

    @staticmethod
    def addCategory(data):

        if not isinstance(data, dict):
            raise ValueError("Invalid category data.")

        name = ProductService.validateText(
            data.get("name"), "Category name", 100
        )

        with Transaction.atomic():

            if CatalogRepository.findCategoryByName(name):
                raise ValueError("Category already exists.")

            category = Category(name=name)

            CatalogRepository.saveCategory(category)

        return category

    @staticmethod
    def getSuppliers():
        return CatalogRepository.findSuppliers()

    @staticmethod
    def addSupplier(data):

        if not isinstance(data, dict):
            raise ValueError("Invalid supplier data.")

        name = ProductService.validateText(
            data.get("name"), "Supplier name", 100
        )

        email = data.get("email")
        phone = data.get("phone")

        if email is not None:
            email = ProductService.validateText(
                email, "Email", 120
            )

        if phone is not None:
            phone = ProductService.validateText(
                phone, "Phone", 30
            )

        with Transaction.atomic():

            supplier = Supplier(
                name=name,
                email=email,
                phone=phone
            )

            CatalogRepository.saveSupplier(supplier)

        return supplier


    # Supplier and category deletion

    @staticmethod
    def deleteCategory(category_id):

        with Transaction.atomic():

            category = CatalogRepository.findCategoryById(
                category_id
            )

            if category is None:
                raise LookupError("Category not found.")

            if CatalogRepository.categoryHasProducts(category_id):
                raise ValueError(
                    "Cannot delete a category containing products."
                )

            CatalogRepository.deleteCategory(category)

    @staticmethod
    def deleteSupplier(supplier_id):

        with Transaction.atomic():

            supplier = CatalogRepository.findSupplierById(
                supplier_id
            )

            if supplier is None:
                raise LookupError("Supplier not found.")

            if CatalogRepository.supplierHasProducts(supplier_id):
                raise ValueError(
                    "Cannot delete a supplier associated with products."
                )

            if CatalogRepository.supplierHasOrders(supplier_id):
                raise ValueError(
                    "Cannot delete a supplier with purchase order history."
                )

            CatalogRepository.deleteSupplier(supplier)
