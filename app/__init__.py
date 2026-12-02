
import os

from flask import Flask, jsonify
from sqlalchemy import event

from config import Config
from app.extensions import db


def create_app(config_class=Config):

    app = Flask(__name__)

    app.config.from_object(config_class)

    os.makedirs(app.instance_path, exist_ok=True)

    # Initialize database
    db.init_app(app)

    # Register database models
    from app import models

    # Initialize authentication
    from app.auth import init_auth

    init_auth(app)

    with app.app_context():

        # Enable SQLite foreign key enforcement
        @event.listens_for(db.engine, "connect")
        def enable_foreign_keys(
            dbapi_connection, connection_record
        ):

            cursor = dbapi_connection.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()

        # Create database tables
        db.create_all()

    # Register authentication routes
    from app.routes.auth_routes import auth_bp

    app.register_blueprint(auth_bp)

    # Register product routes
    from app.routes.product_routes import product_bp

    app.register_blueprint(product_bp)

    # Register category routes
    from app.routes.category_routes import category_bp

    app.register_blueprint(category_bp)

    # Register supplier routes
    from app.routes.supplier_routes import supplier_bp

    app.register_blueprint(supplier_bp)

    # Register stock routes
    from app.routes.stock_routes import stock_bp

    app.register_blueprint(stock_bp)

    # Register low-stock alert routes
    from app.routes.alert_routes import alert_bp

    app.register_blueprint(alert_bp)

    # Register purchase order routes
    from app.routes.order_routes import order_bp

    app.register_blueprint(order_bp)

    # Register report routes
    from app.routes.report_routes import report_bp

    app.register_blueprint(report_bp)

    # Register HTML user interface routes
    from app.routes.ui import ui_bp

    app.register_blueprint(ui_bp)

    @app.route("/", methods=["GET"])
    def index():

        return jsonify({
            "app": "StockSense",
            "status": "running"
        })

    @app.route("/health", methods=["GET"])
    def health():

        return jsonify({
            "status": "ok"
        })

    return app
