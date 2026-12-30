import base64
import io
import sqlite3
import sys
import unittest
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hiring import SCHEMA, hiring_action
from resumes import extract_resume, build_brief


class MVPAlignmentTests(unittest.TestCase):
    def test_text_and_docx_extraction(self):
        text = b"Python and SQL platform projects"
        encoded = base64.b64encode(text).decode()
        self.assertIn("Python", extract_resume({"type": "txt", "data": encoded}))
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, "w") as archive:
            archive.writestr("word/document.xml",
                '<w:document xmlns:w="urn:word"><w:p><w:r><w:t>Python</w:t></w:r></w:p></w:document>')
        encoded = base64.b64encode(buffer.getvalue()).decode()
        self.assertIn("Python", extract_resume({"type": "docx", "data": encoded}))

    def test_weighted_evidence(self):
        brief = build_brief("Python:4, SQL:2, Airflow:2", "Built Python and SQL pipelines")
        self.assertEqual(brief["coverage"], 75)
        self.assertEqual(brief["gaps"], ["airflow"])
        self.assertEqual(len(brief["evidence"]), 3)

    def test_recruitment_journey(self):
        db = sqlite3.connect(":memory:")
        db.row_factory = sqlite3.Row
        self.addCleanup(db.close)
        db.executescript(SCHEMA + """
          CREATE TABLE records(owner TEXT,role TEXT,reference TEXT,stage TEXT);
        """)
        db.executemany("INSERT INTO user_roles VALUES(?,?)",
                       [("expert","hiring expert"),("candidate","job seeker"),("panel","interviewer")])
        status, _, _ = hiring_action(db, "expert", "publish", {
            "title":"Data Engineer", "description":"Build pipelines", "mission":"Reliable data",
            "goal":"Deliver a pipeline", "skills":"Python:5, SQL:3"})
        self.assertEqual(status, 200)
        job = db.execute("SELECT id FROM jobs").fetchone()[0]
        resume = base64.b64encode(b"Python developer with SQL experience").decode()
        status, result, _ = hiring_action(db, "candidate", "apply", {
            "job":job, "resume":{"type":"txt","data":resume}, "consent":True})
        self.assertEqual(status, 200)
        application = result["applications"][0]["id"]
        _, result, _ = hiring_action(db, "expert", "hiring", {})
        self.assertEqual(result["applications"][0]["brief"]["coverage"], 100)
        for owner, action, data in [
            ("expert","invite",{"id":application,"interviewer":"panel","slot":"Tuesday 10 UTC"}),
            ("candidate","accept",{"id":application}),
            ("panel","feedback",{"id":application,"feedback":"Discussed pipeline design"}),
            ("expert","decide",{"id":application,"stage":"Hired"})]:
            status, _, _ = hiring_action(db, owner, action, data)
            self.assertEqual(status, 200)
        self.assertEqual(db.execute("SELECT count(*) FROM records").fetchone()[0], 1)


if __name__ == "__main__":
    unittest.main()
