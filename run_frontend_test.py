from app import create_app
from config import Config


class FrontendTestConfig(Config):
    SQLALCHEMY_DATABASE_URI = "sqlite:///stocksense_frontend_test.db"
    SESSION_COOKIE_NAME = "stocksense_frontend_test_session"


app = create_app(FrontendTestConfig)


if __name__ == "__main__":
    print("StockSense Frontend Testing Environment")
    print("Database:", app.config["SQLALCHEMY_DATABASE_URI"])

    app.run(
        host="127.0.0.1",
        port=5001,
        debug=False
    )
