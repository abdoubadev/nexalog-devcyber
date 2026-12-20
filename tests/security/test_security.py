import unittest
from app import app, db
class SecurityTests(unittest.TestCase):
    def check(self, username, path, expected):
        client = app.test_client()
        if username:
            with db() as cur:
                cur.execute("SELECT id, username, role FROM app_users WHERE username=%s", (username,))
                user = cur.fetchone()
            with client.session_transaction() as session:
                session.update(uid=user["id"], username=user["username"], role=user["role"])
        response = client.get(path)
        self.assertIn(response.status_code, expected)
        return response
    def test_01_health(self): self.assertEqual(self.check(None, "/health", (200,)).json["database"], "OK")
    def test_02_anonymous(self): self.check(None, "/shipments/1", (302, 401, 403))
    def test_03_demo1_own(self): self.check("demo1", "/shipments/1", (200,))
    def test_04_demo1_other(self): self.check("demo1", "/shipments/2", (404,))
    def test_05_demo2_own(self): self.check("demo2", "/shipments/2", (200,))
    def test_06_demo2_other(self): self.check("demo2", "/shipments/1", (404,))
    def test_07_admin(self): self.check("admin", "/shipments/1", (200,)); self.check("admin", "/shipments/2", (200,))
    def test_08_missing(self): self.check("demo1", "/shipments/999999", (404,))
if __name__ == "__main__":
    unittest.main(verbosity=2)
