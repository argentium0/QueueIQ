import os
import tempfile
import pytest
from fastapi.testclient import TestClient

@pytest.fixture(scope="function")
def test_db():
    temp_dir = tempfile.TemporaryDirectory()
    temp_db_path = os.path.join(temp_dir.name, "test_queueiq.db")
    
    # Set env var before importing app
    os.environ["DATABASE_PATH"] = temp_db_path
    
    from backend.app.config import settings
    settings.DATABASE_PATH = temp_db_path
    
    from backend.app.database import init_db
    init_db()
    
    yield temp_db_path
    
    temp_dir.cleanup()

@pytest.fixture(scope="function")
def client(test_db):
    from backend.app.main import app
    with TestClient(app) as test_client:
        yield test_client
