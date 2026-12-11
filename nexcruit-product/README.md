# Nexcruit HRMS

Nexcruit serves its public guided demo, authenticated product and API from one
FastAPI service. The older Freelancing AI app remains in the repo for reference.

## Run locally

From the repository root:

```sh
python3 -m venv .venv
.venv/bin/pip install -r nexcruit-product/requirements.txt
.venv/bin/uvicorn server:app --app-dir nexcruit-product --port 8766
```

Open http://127.0.0.1:8766/. Create separate accounts for a job seeker,
interviewee, interviewer and hiring expert. Publish a role with mission,
goal and skills. Apply, schedule and confirm an interview, submit an evaluation,
and record a hiring decision. The resulting employee record tracks onboarding
and check-in history.

The brief shows whether a required skill is explicitly mentioned in the
application, plus prompts for human verification. External AI inference, mail,
calendar, video, background checks and predictive HR features are outside this
release.

## Launch on Render

Create a Blueprint from this repository's `feature/hrms-ai-demo` branch.
The root `render.yaml` builds the FastAPI container, sets the health check at
`/health`, and mounts the persistent SQLite directory at `/data`. Render's
generated `NEXCRUIT_STAFF_KEY` is in the service's Environment settings.
Distribute it privately to staff enrolling as interviewers or hiring experts.
Keep one service instance with its disk. Use SQLite's online backup API to export
a consistent database backup and confirm restoration before using real records.

The public demo uses fictional data. Use synthetic accounts and candidate
records for release validation. Public deployment on a connected Render
workspace requires a paid plan that supports a persistent disk.
