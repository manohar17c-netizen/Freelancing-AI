"""Role-scoped public job listings and interview workflow."""

import os
from resumes import extract_resume, build_brief, criteria_from_text, ai_questions, ai_review, ai_available, ai_provider

SCHEMA = """
CREATE TABLE IF NOT EXISTS user_roles(username TEXT PRIMARY KEY, role TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS jobs(
    id INTEGER PRIMARY KEY, owner TEXT NOT NULL, title TEXT NOT NULL, description TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS role_briefs(
    job INTEGER PRIMARY KEY, mission TEXT NOT NULL, goal TEXT NOT NULL, skills TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS performance_checkins(
    record INTEGER NOT NULL, feedback TEXT NOT NULL, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS ai_reviews(
    application INTEGER PRIMARY KEY, review TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS application_reports(
    application INTEGER PRIMARY KEY, source TEXT NOT NULL, questions TEXT
);
CREATE TABLE IF NOT EXISTS applications(
    id INTEGER PRIMARY KEY, job INTEGER NOT NULL, candidate TEXT NOT NULL,
    statement TEXT NOT NULL, stage TEXT NOT NULL DEFAULT 'Applied',
    interviewer TEXT, slot TEXT, accepted INTEGER NOT NULL DEFAULT 0,
    feedback TEXT, UNIQUE(job, candidate)
);
"""
ROLES = ("job seeker", "interviewee", "interviewer", "hiring expert")


def field(data, key, limit):
    value = data.get(key, "")
    if not isinstance(value, str) or not 0 < len(value.strip()) <= limit:
        raise ValueError()
    return value.strip()


def add_sample_application(db, job, profile):
    row = db.execute("SELECT id,summary FROM sample_profiles WHERE id=? AND kind='job seeker'", (profile,)).fetchone()
    if not row:
        return False
    application = db.execute("""INSERT INTO applications(job,candidate,statement)
        VALUES(?,?,?) ON CONFLICT(job,candidate) DO NOTHING RETURNING id""",
        (job, 'sample:' + row[0], row[1])).fetchone()
    if not application:
        return False
    db.execute("INSERT INTO application_reports(application,source) VALUES(?,?)", (application[0], "Fictional sample"))
    return True


def load_sample_round(db, owner):
    claimed = db.execute("INSERT INTO sample_rounds(owner) VALUES(?) ON CONFLICT(owner) DO NOTHING RETURNING owner", (owner,)).fetchone()
    if not claimed:
        return False
    rounds = [
        ("Practice Data Engineer", "Build and maintain reliable analytics pipelines.",
         "Make reporting data dependable.", "Deliver a documented daily data pipeline.",
         "Python:5, SQL:5, Airflow:3, Spark:3, Data modeling:3", (21, 22, 23)),
        ("Practice Recruiting Specialist", "Coordinate structured recruiting and onboarding.",
         "Make hiring handoffs consistent.", "Document a repeatable hiring workflow.",
         "Sourcing:4, Interviewing:5, ATS:4, Stakeholder communication:3, Onboarding:3", (61, 62, 63)),
    ]
    for title, description, mission, goal, skills, candidates in rounds:
        job = db.execute("INSERT INTO jobs(owner,title,description) VALUES(?,?,?) RETURNING id",
                         (owner, title, description)).fetchone()[0]
        db.execute("INSERT INTO role_briefs VALUES(?,?,?,?)", (job, mission, goal, skills))
        for candidate in candidates:
            add_sample_application(db, job, f"candidate-{candidate:03}")
    return True


def hiring_action(db, owner, endpoint, data):
    role_row = db.execute("SELECT role FROM user_roles WHERE username=?", (owner,)).fetchone()
    if not role_row:
        return 403, {"error": "Account role not found."}, None
    role = role_row[0]
    job_id = data.get("job")
    application_id = data.get("id")
    if endpoint == "sample-library":
        columns = ("id", "kind", "title", "level", "skills", "summary", "source_url")
        rows = db.execute("SELECT id,kind,title,level,skills,summary,source_url FROM sample_profiles ORDER BY id").fetchall()
        return 200, {"profiles": [dict(zip(columns, row)) for row in rows]}, None
    if endpoint == "sample-round" and role == "hiring expert":
        if not load_sample_round(db, owner):
            return 409, {"error": "Your practice round has already been loaded."}, None
    elif endpoint == "sample-add" and role == "hiring expert":
        if not db.execute("SELECT 1 FROM jobs WHERE id=? AND owner=?", (job_id, owner)).fetchone():
            return 404, {"error": "Choose one of your published jobs."}, None
        if not add_sample_application(db, job_id, data.get("profile")):
            return 409, {"error": "Sample profile unavailable or already added to this job."}, None
    elif endpoint == "publish" and role == "hiring expert":
        criteria_from_text(optional(data, "skills", 500))
        job = db.execute("INSERT INTO jobs(owner,title,description) VALUES(?,?,?) RETURNING id",
                         (owner, field(data, "title", 120), field(data, "description", 2000)))
        db.execute("INSERT INTO role_briefs VALUES(?,?,?,?)", (
            job.fetchone()[0], optional(data, "mission", 1000), optional(data, "goal", 500),
            optional(data, "skills", 500),
        ))
    elif endpoint == "apply" and role in ("job seeker", "interviewee"):
        if not db.execute("SELECT 1 FROM jobs WHERE id=?", (job_id,)).fetchone():
            return 404, {"error": "Job unavailable."}, None
        resume = data.get("resume")
        if resume:
            if data.get("consent") is not True:
                raise ValueError("Confirm you have permission to submit this resume.")
            statement = extract_resume(resume)
        else:
            statement = field(data, "statement", 1000)
        application = db.execute("INSERT INTO applications(job,candidate,statement) VALUES(?,?,?) RETURNING id",
                                 (job_id, owner, statement))
        db.execute("INSERT INTO application_reports(application,source) VALUES(?,?)",
                   (application.fetchone()[0], "Resume text" if resume else "Typed statement"))
    elif endpoint in ("questions", "review") and role in ("hiring expert", "interviewer"):
        import json
        condition = "j.owner=?" if role == "hiring expert" else "a.interviewer=?"
        row = db.execute("""
            SELECT a.statement,b.skills,b.goal FROM applications a
            JOIN jobs j ON j.id=a.job LEFT JOIN role_briefs b ON b.job=j.id
            WHERE a.id=? AND """ + condition, (application_id, owner)).fetchone()
        if not row:
            return 404, {"error": "Application unavailable."}, None
        if endpoint == "review":
            if data.get("consent") is not True:
                raise ValueError("Confirm the AI review data notice.")
            review = ai_review(row[1] or "", row[0], row[2] or "")
            db.execute("INSERT INTO ai_reviews VALUES(?,?) ON CONFLICT(application) DO UPDATE SET review=excluded.review",
                       (application_id, json.dumps(review)))
        else:
            questions = ai_questions(build_brief(row[1] or "", row[0]), row[2] or "", row[1] or "")
        if endpoint == "questions":
            db.execute("""INSERT INTO application_reports(application,source,questions) VALUES(?, 'Typed statement', ?)
            ON CONFLICT(application) DO UPDATE SET questions=excluded.questions""",
                   (application_id, json.dumps(questions)))
    elif endpoint == "invite" and role == "hiring expert":
        interviewer = field(data, "interviewer", 64).lower()
        if not db.execute("SELECT 1 FROM user_roles WHERE username=? AND role='interviewer'", (interviewer,)).fetchone():
            return 400, {"error": "Enter a registered interviewer username."}, None
        updated = db.execute("""
            UPDATE applications SET stage='Interview', interviewer=?, slot=?, accepted=0, feedback=NULL
            WHERE id=? AND stage IN ('Applied','Interview') AND job IN (SELECT id FROM jobs WHERE owner=?)
            """, (interviewer, field(data, "slot", 100), application_id, owner))
        if not updated.rowcount:
            return 404, {"error": "Application unavailable for scheduling."}, None
    elif endpoint == "accept" and role in ("job seeker", "interviewee"):
        updated = db.execute("""
            UPDATE applications SET accepted=1 WHERE id=? AND candidate=? AND stage='Interview'
            """, (application_id, owner))
        if not updated.rowcount:
            return 404, {"error": "Invitation unavailable."}, None
    elif endpoint == "feedback" and role == "interviewer":
        updated = db.execute("""
            UPDATE applications SET feedback=? WHERE id=? AND interviewer=? AND stage='Interview' AND accepted=1
            """, (field(data, "feedback", 2000), application_id, owner))
        if not updated.rowcount:
            return 404, {"error": "Confirmed interview unavailable."}, None
    elif endpoint == "decide" and role == "hiring expert":
        stage = data.get("stage")
        if stage not in ("Hired", "Closed"):
            raise ValueError()
        updated = db.execute("""
            UPDATE applications SET stage=? WHERE id=? AND stage IN ('Applied','Interview')
            AND job IN (SELECT id FROM jobs WHERE owner=?)
            """, (stage, application_id, owner))
        if not updated.rowcount:
            return 404, {"error": "Application unavailable for decision."}, None
        if stage == "Hired":
            db.execute("""
                INSERT INTO records(owner,role,reference,stage)
                SELECT j.owner,j.title,'application-' || a.id,'Hired'
                FROM applications a JOIN jobs j ON j.id=a.job WHERE a.id=?
                """, (application_id,))
    elif endpoint != "hiring":
        return 403, {"error": "Your role cannot perform this action."}, None

    jobs = [dict(row) for row in db.execute(
        "SELECT id,title,description, goal FROM jobs LEFT JOIN role_briefs ON role_briefs.job=jobs.id ORDER BY id DESC"
    )] if role in ("job seeker", "interviewee") else []
    if role == "hiring expert":
        jobs = [dict(row) for row in db.execute(
            "SELECT id,title,description FROM jobs WHERE owner=? ORDER BY id DESC", (owner,))]
    conditions = {
        "hiring expert": "j.owner=?",
        "interviewer": "a.interviewer=?",
        "job seeker": "a.candidate=?",
        "interviewee": "a.candidate=?",
    }
    applications = [dict(row) for row in db.execute("""
        SELECT a.id,a.job,j.title,a.candidate,a.statement,a.stage,a.interviewer,a.slot,a.accepted,a.feedback,
               (SELECT review FROM ai_reviews WHERE application=a.id) AS ai_review,
               (SELECT source FROM application_reports WHERE application=a.id) AS source,
               (SELECT questions FROM application_reports WHERE application=a.id) AS ai_questions,
               b.mission,b.goal,b.skills
        FROM applications a JOIN jobs j ON j.id=a.job
        LEFT JOIN role_briefs b ON b.job=j.id WHERE """ + conditions[role] + " ORDER BY a.id DESC", (owner,))]
    for application in applications:
        skills = application.pop("skills") or ""
        if role in ("job seeker", "interviewee"):
            application.pop("ai_review")
            application.pop("ai_questions")
            application.pop("feedback")
            application.pop("mission")
        else:
            application["brief"] = build_brief(skills, application["statement"])
            import json
            review = application.pop("ai_review")
            application["ai_review"] = json.loads(review) if review else None
            generated = application.pop("ai_questions")
            if generated:
                application["brief"]["questions"] = json.loads(generated)
                application["brief"]["method"] = "Weighted keyword evidence · AI-generated questions"
            application["ai_available"] = ai_available()
            application["ai_provider"] = ai_provider() if ai_available() else None
    return 200, {"role": role, "jobs": jobs, "applications": applications}, None


def optional(data, key, limit):
    value = data.get(key, "")
    if not isinstance(value, str) or len(value) > limit:
        raise ValueError()
    return value.strip()
