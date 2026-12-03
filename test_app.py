import unittest

from app import app


class RouteTests(unittest.TestCase):
    def test_healthz_returns_ok(self):
        response = app.test_client().get("/healthz")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), {"status": "ok"})

    def test_message_lifecycle(self):
        client = app.test_client()
        created = client.post("/messages", json={"text": "Hello, world!"})
        self.assertEqual(created.status_code, 201)
        message = created.get_json()
        self.assertEqual(message["text"], "Hello, world!")

        location = created.headers["Location"]
        self.assertEqual(location, f"/messages/{message['id']}")
        self.assertIn(message, client.get("/messages").get_json())
        self.assertEqual(client.get(location).get_json(), message)

        updated = client.put(location, json={"text": "Updated message"})
        self.assertEqual(updated.status_code, 200)
        self.assertEqual(client.get(location).get_json(), {"id": message["id"], "text": "Updated message"})

        self.assertEqual(client.delete(location).status_code, 204)
        self.assertEqual(client.get(location).status_code, 404)
