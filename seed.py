
from decimal import Decimal

from app import create_app
from app.extensions import db
from app.models import User, Category, Supplier, Product


app = create_app()


def seed_database():

    with app.app_context():

        # 1. Create demo users
        users = [
            ("Shop Owner", "admin@stocksense.test",
             "Admin123!", "admin"),

            ("Shop Staff", "staff@stocksense.test",
             "Staff123!", "staff"),
        ]

        for name, email, password, role in users:

            user = User.query.filter_by(email=email).first()

            if user is None:
                user = User(
                    name=name,
                    email=email,
                    role=role
                )

                user.set_password(password)
                db.session.add(user)

        # 2. Create categories
        category_names = [
            "Beverages",
            "Snacks",
            "Dairy"
        ]

        categories = {}

        for name in category_names:

            category = Category.query.filter_by(
                name=name
            ).first()

            if category is None:
                category = Category(name=name)
                db.session.add(category)

            categories[name] = category

        # 3. Create suppliers
        supplier_data = [
            ("Demo Food Supply", "food@example.com"),
            ("Demo Beverage Supply", "drinks@example.com"),
        ]

        suppliers = {}

        for name, email in supplier_data:

            supplier = Supplier.query.filter_by(
                name=name
            ).first()

            if supplier is None:
                supplier = Supplier(
                    name=name,
                    email=email
                )

                db.session.add(supplier)

            suppliers[name] = supplier

        db.session.flush()

        # 4. Create sample products
        # Name, SKU, category, supplier,
        # unit price, quantity, reorder level

        products = [
            ("Water", "P001", "Beverages",
             "Demo Beverage Supply", "10.00", 50, 10),

            ("Orange Juice", "P002", "Beverages",
             "Demo Beverage Supply", "35.00", 4, 5),

            ("Cola", "P003", "Beverages",
             "Demo Beverage Supply", "30.00", 25, 10),

            ("Coffee", "P004", "Beverages",
             "Demo Beverage Supply", "120.00", 3, 5),

            ("Tea", "P005", "Beverages",
             "Demo Beverage Supply", "60.00", 20, 5),

            ("Chocolate", "P006", "Snacks",
             "Demo Food Supply", "40.00", 30, 10),

            ("Chips", "P007", "Snacks",
             "Demo Food Supply", "35.00", 8, 10),

            ("Biscuits", "P008", "Snacks",
             "Demo Food Supply", "25.00", 20, 5),

            ("Crackers", "P009", "Snacks",
             "Demo Food Supply", "20.00", 15, 5),

            ("Cookies", "P010", "Snacks",
             "Demo Food Supply", "45.00", 5, 5),

            ("Milk", "P011", "Dairy",
             "Demo Food Supply", "40.00", 12, 5),

            ("Yogurt", "P012", "Dairy",
             "Demo Food Supply", "35.00", 2, 5),

            ("Cheese", "P013", "Dairy",
             "Demo Food Supply", "90.00", 15, 5),

            ("Butter", "P014", "Dairy",
             "Demo Food Supply", "100.00", 10, 5),

            ("Cream", "P015", "Dairy",
             "Demo Food Supply", "50.00", 0, 5),
        ]

        for data in products:

            name, sku, category, supplier, price, quantity, reorder = data

            existing = Product.query.filter_by(
                sku=sku
            ).first()

            if existing is None:

                product = Product(
                    name=name,
                    sku=sku,
                    category_id=categories[category].category_id,
                    supplier_id=suppliers[supplier].supplier_id,
                    unit_price=Decimal(price),
                    quantity=quantity,
                    reorder_level=reorder
                )

                db.session.add(product)

        # 5. Save all records
        try:
            db.session.commit()
        except Exception:
            db.session.rollback()
            raise

        # 6. Display database summary
        print("Database seeded successfully!")
        print("Users:", User.query.count())
        print("Categories:", Category.query.count())
        print("Suppliers:", Supplier.query.count())
        print("Products:", Product.query.count())

        low_stock = Product.query.filter(
            Product.quantity <= Product.reorder_level
        ).count()

        print("Low-stock products:", low_stock)


if __name__ == "__main__":
    seed_database()
