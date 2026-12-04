from app.extensions import db
from app.models import Category, Supplier, Product, PurchaseOrder


class CatalogRepository:

    @staticmethod
    def findCategories():
        return db.session.scalars(
            db.select(Category).order_by(
                Category.category_id
            )
        ).all()

    @staticmethod
    def findCategoryById(category_id):
        return db.session.get(Category, category_id)

    @staticmethod
    def findCategoryByName(name):
        return db.session.scalar(
            db.select(Category).where(
                Category.name == name
            )
        )

    @staticmethod
    def saveCategory(category):
        db.session.add(category)
        db.session.flush()
        return category

    @staticmethod
    def findSuppliers():
        return db.session.scalars(
            db.select(Supplier).order_by(
                Supplier.supplier_id
            )
        ).all()

    @staticmethod
    def findSupplierById(supplier_id):
        return db.session.get(Supplier, supplier_id)

    @staticmethod
    def saveSupplier(supplier):
        db.session.add(supplier)
        db.session.flush()
        return supplier

    # Supplier and category deletion support

    @staticmethod
    def categoryHasProducts(category_id):
        return db.session.scalar(
            db.select(Product.product_id).where(
                Product.category_id == category_id
            ).limit(1)
        ) is not None

    @staticmethod
    def supplierHasProducts(supplier_id):
        return db.session.scalar(
            db.select(Product.product_id).where(
                Product.supplier_id == supplier_id
            ).limit(1)
        ) is not None

    @staticmethod
    def supplierHasOrders(supplier_id):
        return db.session.scalar(
            db.select(PurchaseOrder.order_id).where(
                PurchaseOrder.supplier_id == supplier_id
            ).limit(1)
        ) is not None

    @staticmethod
    def deleteCategory(category):
        db.session.delete(category)
        db.session.flush()

    @staticmethod
    def deleteSupplier(supplier):
        db.session.delete(supplier)
        db.session.flush()
