"""
Простое веб-приложение (REST API для заметок) — мишень для пайплайна безопасности.

В коде намеренно оставлены типичные уязвимости, чтобы продемонстрировать,
как их находят инструменты SAST/SCA. Это учебный приём: пайплайн должен
что-то находить, иначе непонятно, работает ли он.

ВНИМАНИЕ: код учебный, в продакшен в таком виде не идёт.
"""

import sqlite3
import subprocess
from flask import Flask, request, jsonify

app = Flask(__name__)

DB_PATH = "notes.db"


def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        "CREATE TABLE IF NOT EXISTS notes "
        "(id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT, body TEXT)"
    )
    conn.commit()
    conn.close()


@app.route("/health")
def health():
    return jsonify({"status": "ok"})


@app.route("/notes", methods=["GET"])
def list_notes():
    conn = sqlite3.connect(DB_PATH)
    rows = conn.execute("SELECT id, title, body FROM notes").fetchall()
    conn.close()
    return jsonify([{"id": r[0], "title": r[1], "body": r[2]} for r in rows])


@app.route("/notes/search")
def search_notes():
    # УЯЗВИМОСТЬ (SQL Injection, CWE-89): запрос склеивается со строкой.
    # Bandit пометит это правилом B608. Правильно — параметризованный запрос.
    keyword = request.args.get("q", "")
    conn = sqlite3.connect(DB_PATH)
    query = "SELECT id, title, body FROM notes WHERE title LIKE '%" + keyword + "%'"
    rows = conn.execute(query).fetchall()
    conn.close()
    return jsonify([{"id": r[0], "title": r[1]} for r in rows])


@app.route("/notes", methods=["POST"])
def create_note():
    data = request.get_json(force=True)
    conn = sqlite3.connect(DB_PATH)
    # Здесь параметризация сделана правильно — для контраста с search.
    conn.execute(
        "INSERT INTO notes (title, body) VALUES (?, ?)",
        (data.get("title", ""), data.get("body", "")),
    )
    conn.commit()
    conn.close()
    return jsonify({"status": "created"}), 201


@app.route("/ping")
def ping():
    # УЯЗВИМОСТЬ (Command Injection, CWE-78): пользовательский ввод в shell.
    # Bandit пометит правилом B602/B605. Правильно — без shell=True и с валидацией.
    host = request.args.get("host", "127.0.0.1")
    result = subprocess.check_output("ping -c 1 " + host, shell=True)
    return result


if __name__ == "__main__":
    init_db()
    # УЯЗВИМОСТЬ (debug=True в проде): Bandit правило B201.
    app.run(host="0.0.0.0", port=5000, debug=True)
