"""Exercise the public app and recruit-to-performance flow against SQLite."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

import server
import database


class ReleaseTest(unittest.TestCase):
    def test_role_workflow_and_restart(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(
            database, "SQLITE_PATH", Path(directory) / "release.db"
        ), patch.object(database, "DATABASE_URL", ""):
            with TestClient(server.app, base_url="https://testserver") as client:
                with patch.object(server, "HTTPS", True), patch.dict(
                    server.os.environ, {"NEXCRUIT_STAFF_KEY": "synthetic-enrollment-key"}
                ):
                    self.exercise(client)
            with TestClient(server.app, base_url="https://testserver") as restarted:
                restarted.cookies.set(server.COOKIE, self.expert_token)
                data = restarted.get("/product/api/records").json()
                self.assertEqual(data["records"][0]["history"][0]["feedback"], "First milestone reviewed.")

    def exercise(self, client):
        def post(action, **payload):
            return client.post("/product/api/" + action, headers={"Origin": "https://testserver"}, json=payload)

        def switch(token):
            client.cookies.clear()
            client.cookies.set(server.COOKIE, token)

        def register(username, role):
            client.cookies.clear()
            response = post("register", username=username, password="synthetic-passphrase-123",
                            role=role, staff_key="synthetic-enrollment-key")
            self.assertEqual(response.status_code, 200, response.text)
            return client.cookies.get(server.COOKIE)

        self.assertEqual(client.get("/health").json(), {"status": "ok"})
        self.assertIn("Try a free demo", client.get("/").text)
        self.assertEqual(client.get("/product/").status_code, 200)
        self.assertEqual(client.get("/product/api/hiring").status_code, 401)
        self.assertEqual(client.post("/product/api/register", json={}).status_code, 403)
        self.assertEqual(post("register", username="unauthorized", password="synthetic-passphrase-123",
                              role="hiring expert").status_code, 403)

        self.expert_token = register("expert", "hiring expert")
        interviewer = register("reviewer", "interviewer")
        candidate = register("candidate", "job seeker")
        outsider = register("outsider", "interviewee")
        switch(self.expert_token)
        self.assertEqual(post("publish", title="Data Engineer", description="Build quality dashboards",
                              mission="Trust in data", goal="Deliver first dashboard", skills="Python, SQL").status_code, 200)
        switch(candidate)
        job = client.get("/product/api/hiring").json()["jobs"][0]["id"]
        application = post("apply", job=job, statement="I used Python.").json()["applications"][0]["id"]
        switch(self.expert_token)
        invitation = post("invite", id=application, interviewer="reviewer", slot="10:00 UTC").json()
        self.assertEqual(invitation["applications"][0]["brief"]["coverage"], 50)
        switch(outsider)
        self.assertEqual(post("accept", id=application).status_code, 404)
        switch(candidate)
        self.assertEqual(post("accept", id=application).status_code, 200)
        switch(interviewer)
        self.assertEqual(post("feedback", id=application, feedback="Strong Python evidence").status_code, 200)
        switch(candidate)
        self.assertNotIn("feedback", client.get("/product/api/hiring").json()["applications"][0])
        switch(self.expert_token)
        self.assertEqual(post("decide", id=application, stage="Hired").status_code, 200)
        record = client.get("/product/api/records").json()["records"][0]
        self.assertEqual(record["goal"], "Deliver first dashboard")
        self.assertEqual(post("update", id=record["id"], stage="Hired", onboarding=True,
                              checkin="First milestone reviewed.").status_code, 200)


if __name__ == "__main__":
    unittest.main()
