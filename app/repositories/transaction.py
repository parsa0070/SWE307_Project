
from contextlib import contextmanager

from app.extensions import db


class Transaction:

    @staticmethod
    def commit():
        db.session.commit()

    @staticmethod
    def rollback():
        db.session.rollback()

    @staticmethod
    @contextmanager
    def atomic():
        try:
            yield
            db.session.commit()

        except Exception:
            db.session.rollback()
            raise
