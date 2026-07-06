import importlib

import pytest
from fastapi.testclient import TestClient


@pytest.fixture()
def client(tmp_path, monkeypatch):
    db_file = tmp_path / "teste_bd.sqlite3"
    monkeypatch.setenv("CLIENTES_DB", str(db_file))

    import app as app_module

    app_module = importlib.reload(app_module)
    app_module.init_db()

    with TestClient(app_module.app) as test_client:
        yield test_client
