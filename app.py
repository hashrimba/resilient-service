from itertools import count
from os import getenv
from threading import Lock

from flask import Flask, request, url_for

app = Flask(__name__)
messages: dict[int, str] = {}
message_ids = count(1)
messages_lock = Lock()


@app.get("/")
def hello() -> dict[str, str]:
    return {"message": "Hello, world!"}


@app.get("/healthz")
def healthz() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/version")
def version() -> dict[str, str]:
    return {"version": getenv("APP_VERSION", "v1")}


def read_message_text() -> str | None:
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return None

    text = payload.get("text")
    if isinstance(text, str) and text.strip():
        return text
    return None


@app.get("/messages")
def list_messages() -> list[dict[str, int | str]]:
    with messages_lock:
        return [{"id": message_id, "text": text} for message_id, text in messages.items()]


@app.post("/messages")
def create_message():
    text = read_message_text()
    if text is None:
        return {"error": "text must be a non-empty string"}, 400

    with messages_lock:
        message_id = next(message_ids)
        messages[message_id] = text

    location = url_for("get_message", message_id=message_id)
    return {"id": message_id, "text": text}, 201, {"Location": location}


@app.get("/messages/<int:message_id>")
def get_message(message_id: int):
    with messages_lock:
        text = messages.get(message_id)

    if text is None:
        return {"error": "message not found"}, 404

    return {"id": message_id, "text": text}


@app.put("/messages/<int:message_id>")
def update_message(message_id: int):
    text = read_message_text()
    if text is None:
        return {"error": "text must be a non-empty string"}, 400

    with messages_lock:
        if message_id not in messages:
            return {"error": "message not found"}, 404
        messages[message_id] = text

    return {"id": message_id, "text": text}


@app.delete("/messages/<int:message_id>")
def delete_message(message_id: int):
    with messages_lock:
        deleted = messages.pop(message_id, None)

    if deleted is None:
        return {"error": "message not found"}, 404

    return "", 204
