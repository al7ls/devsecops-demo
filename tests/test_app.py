"""
Базовые тесты приложения. Запуск: python -m pytest -v
Проверяют, что эндпоинты работают (healthcheck, чтение и создание заметок).
"""

import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "app"))

import app as app_module


def setup_module(module):
    # Используем временный файл БД, чтобы таблица сохранялась между соединениями.
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    app_module.DB_PATH = path
    app_module.init_db()


def teardown_module(module):
    if os.path.exists(app_module.DB_PATH):
        os.remove(app_module.DB_PATH)


def get_client():
    app_module.app.config["TESTING"] = True
    return app_module.app.test_client()


def test_health():
    client = get_client()
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.get_json()["status"] == "ok"


def test_list_notes_empty_ok():
    client = get_client()
    resp = client.get("/notes")
    assert resp.status_code == 200
    assert isinstance(resp.get_json(), list)


def test_create_and_read_note():
    client = get_client()
    create = client.post("/notes", json={"title": "test", "body": "hello"})
    assert create.status_code == 201

    notes = client.get("/notes").get_json()
    assert any(n["title"] == "test" for n in notes)
