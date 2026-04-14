import pytest
from api.app import create_app, db as _db
from config import ConfigClass
import os

class TestConfig(ConfigClass):
    TESTING = True
    ALCHEMICAL_DATABASE_URL = 'sqlite:///:memory:'

@pytest.fixture
def app():
    app = create_app(TestConfig)
    with app.app_context():
        _db.create_all()
        yield app
        # For alchemical, _db.session might be just a session object, not scoped
        # Let's try to just close it if remove doesn't exist
        if hasattr(_db.session, 'remove'):
            _db.session.remove()
        else:
            _db.session.close()
        _db.drop_all()

@pytest.fixture
def client(app):
    return app.test_client()

@pytest.fixture
def runner(app):
    return app.test_cli_runner()
