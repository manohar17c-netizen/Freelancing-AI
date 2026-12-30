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
application, plus prompts for human verification. Optional AI inference is described below. Mail,
calendar, video, background checks and predictive HR features are outside this
release.

## Render Free + Neon PostgreSQL

The app uses PostgreSQL whenever `DATABASE_URL` is set. Without it, local
previews use SQLite. The Render Blueprint requires PostgreSQL and will fail
startup if the connection string is missing.

1. Create a Free project at https://console.neon.tech/ and choose a region
   close to the Render service. Open **Connect** and copy the PostgreSQL
   connection string, including its SSL parameters.
2. Push the updated branch to GitHub. In Render, choose **New → Blueprint**,
   connect the repository and select `feature/hrms-ai-demo`. Review and deploy.
3. Enter the Neon connection string as `DATABASE_URL` when prompted.
   For an existing service, add it under **Environment → Add variable** and
   select **Save and deploy**. Blueprint updates do not prompt for new secrets.
4. Add `ANTHROPIC_API_KEY` in the same Environment page for optional Claude
   review. The Blueprint already selects `NEXCRUIT_AI_PROVIDER=anthropic`.
5. Open the Render service URL and complete a fictional recruitment workflow.
   Free Render instances can sleep; data in Neon persists across app restarts.

Existing SQLite data is not copied automatically. For an authorized, consistent
SQLite backup and an **empty** destination database, set `DATABASE_URL`
privately and run from the repository root:

```sh
.venv/bin/python nexcruit-product/migrate_sqlite.py /path/to/backup.sqlite3
```

The script copies workspace records and accounts, omits sessions and temporary
counters, and updates generated IDs. Back up first and verify the destination.
Users sign in again. Use fictional data for the public preview. Render and Neon
free allowances have limits and can change; Claude API usage is billed separately.

## Signed BPP report alignment

The recruitment-first MVP follows sections 3.1, 5.2 and 5.7 of the signed
Group C7 report. The public guided tour uses fictional, pre-entered evidence.
The product workspace at /product/ persists the connected application journey.

- Define organisation mission, manager outcomes and weighted role skills.
  Enter criteria as `Python:5, SQL:3` with weights from 1 to 5.
- Candidates upload a fictional text-based PDF, DOCX or TXT resume (up to 2 MB).
  Extracted text is stored in the preview database. Scanned PDFs and OCR are
  outside this release.
- Review a role-grouped shortlist, weighted skill mentions, source excerpts,
  gaps and a printable Executive Candidate Report. Keyword coverage is a
  deterministic aid, not a measure of candidate quality.
- Interviewers receive briefs, candidates confirm invitations, interviewers
  record feedback and hiring experts record the final decision.
- Optional AI review can extract role-related evidence and draft questions.
  Set `ANTHROPIC_API_KEY` for Claude or `OPENAI_API_KEY` for OpenAI in the server
  environment. Set `NEXCRUIT_AI_PROVIDER` to `anthropic` or `openai` to choose
  explicitly when both are configured. Optionally set `NEXCRUIT_AI_MODEL` to
  an available model ID. The review requires an explicit consent checkbox and sends
  fictional resume text, role criteria and goals to the configured provider (Claude by default when its key is present).
  Without a key, the application uses clearly labelled standard questions.
  AI output is advisory and needs human verification.
- Onboarding and check-ins are limited roadmap previews. Live calendar/email
  integration, external verification, digital-footprint synthesis, learned
  ranking and predictive HR are not implemented. No production accuracy or
  compliance claims are made.

Run the alignment checks with
`.venv/bin/python -m unittest discover -s nexcruit-product/tests -p test_mvp_alignment.py`.

## Gemini free-tier practice questions

Create an API key in [Google AI Studio](https://aistudio.google.com/apikey) using a project eligible for the free tier. In the Render service's Environment settings, add `GEMINI_API_KEY` with the key and set `NEXCRUIT_AI_PROVIDER=gemini`. If `NEXCRUIT_AI_MODEL` is already set, change it to `gemini-3.1-flash-lite` or remove it to use the default. Save and deploy.

Gemini mode generates interview questions from a fixed list of generic role skills. Resume text, candidate-derived gaps and free-text goals are never sent to Gemini. AI-assisted resume review is unavailable in this mode; local skill matching remains available. Use fictional, non-confidential demo data. Check [Google's terms](https://ai.google.dev/gemini-api/terms) and [pricing](https://ai.google.dev/gemini-api/docs/pricing) for eligibility and limits. The Blueprint defaults to Claude, so check the provider setting after applying a Blueprint update.

## Claude setup

1. Sign in to the Claude Console at https://platform.claude.com/keys/api-keys
   using your preferred account. Create a Developer API key.
2. For a local launch from the repository root, enter the key privately:

   ```zsh
   read -s "ANTHROPIC_API_KEY?Claude API key: "; echo
   export ANTHROPIC_API_KEY
   export NEXCRUIT_AI_PROVIDER=anthropic
   NEXCRUIT_DB="$PWD/.venv/nexcruit-preview.db" .venv/bin/uvicorn server:app --app-dir nexcruit-product --host 127.0.0.1 --port 8766
   ```

3. On Render, add ANTHROPIC_API_KEY and NEXCRUIT_AI_PROVIDER=anthropic in the
   service's Environment settings, then redeploy. Choose a model with
   NEXCRUIT_AI_MODEL if needed. Never put the key in the repository or browser.
4. Open an executive candidate brief, confirm the fictional-data notice and
   select Run AI-assisted review. API usage may incur charges. The connection
   is only exercised when a user requests AI review or question generation.

## Publish the black-and-gold workspace on Render

1. Commit and push the updated repository to `feature/hrms-ai-demo` on GitHub.
2. In Render, create a Blueprint from that repository and branch. The root
   `render.yaml` defines the free Docker web service and requires Neon via DATABASE_URL.
   If a service already exists, check its branch and deploy the latest commit.
3. In the service's Environment page add `ANTHROPIC_API_KEY` with your Claude
   Developer API key and `NEXCRUIT_AI_PROVIDER` with value `anthropic`.
   Keep the key out of GitHub and browser code.
4. Save and deploy. Open the service URL and visit /product/?action=signup.
   A hiring expert can open an executive brief and opt into AI review using
   fictional data. Claude API usage may incur separate charges.

The provided Blueprint uses Free compute and Neon PostgreSQL. Render may
spin down after inactivity. Claude API usage is separate.
