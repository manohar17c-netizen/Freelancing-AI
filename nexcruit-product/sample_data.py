"""Fictional practice profiles inspired by public occupational descriptions."""

SOFTWARE = "https://www.onetonline.org/link/summary/15-1252.00"
HR = "https://www.onetonline.org/link/summary/13-1071.00"
RESEARCH = "https://www.onetonline.org/link/summary/13-1161.00"
DESIGN = "https://www.onetonline.org/link/summary/15-1255.00"
QUALITY = "https://www.onetonline.org/link/summary/15-1253.00"

# Each specialty has ten distinct project scenarios. All people and projects are fictional.
SPECIALTIES = [
    ("Backend Engineer", "Python, SQL, FastAPI, PostgreSQL, Redis", SOFTWARE, [
        "built an order service with Python and FastAPI; used PostgreSQL for order history and measured response times",
        "maintained a billing API with Python and SQL; added regression tests for invoice rounding",
        "moved a catalog service to FastAPI and used Redis for frequently read product listings",
        "implemented paginated reports in Python and SQL and documented the API for a partner team",
        "maintained PostgreSQL queries for a booking service; investigated slow reports with query plans",
        "built a Python import worker with retry handling and stored import status in PostgreSQL",
        "worked on a FastAPI inventory endpoint and added tests for stock reconciliation",
        "created a Redis-backed cache for a product search service and measured cache hit rates",
        "wrote SQL migrations and Python tests for an account preferences service",
        "delivered a Python API for shipment tracking and documented error responses for support",
    ]),
    ("Frontend Engineer", "JavaScript, React, TypeScript, CSS, Testing", SOFTWARE, [
        "built a React order dashboard in TypeScript with responsive CSS and component Testing",
        "maintained a JavaScript checkout flow and documented browser behavior with Testing",
        "created React forms for a booking tool with TypeScript validation and accessible labels",
        "refactored CSS for a responsive catalog and wrote JavaScript interaction tests",
        "built a TypeScript reporting table in React with sorting and keyboard navigation",
        "maintained a React support console and added Testing for loading and error states",
        "implemented a JavaScript search interface with debouncing and responsive CSS",
        "created a React component library and wrote TypeScript examples for designers",
        "tested CSS layouts across screen sizes for a customer onboarding page",
        "built a React scheduling view with JavaScript and documented interaction states",
    ]),
    ("Data Engineer", "Python, SQL, Airflow, Spark, Data modeling", SOFTWARE, [
        "built Python and SQL ingestion jobs for retail orders and scheduled them with Airflow",
        "maintained Spark transformations and added SQL checks for duplicate shipment records",
        "created a Python pipeline for usage events and documented the Data modeling decisions",
        "scheduled daily finance extracts in Airflow and wrote SQL reconciliation checks",
        "used Spark to aggregate product events and tracked data freshness for analysts",
        "built SQL reporting tables and maintained Python jobs for subscription metrics",
        "designed a Data modeling layer for inventory and tested daily Airflow runs",
        "reworked a Python ingestion job to handle late events and logged failed rows",
        "maintained SQL transformations for customer support metrics and reviewed anomalies",
        "built a Spark batch job for shipping events and documented recovery procedures",
    ]),
    ("Analytics Specialist", "SQL, Excel, Tableau, Statistics, Python", RESEARCH, [
        "used SQL and Tableau to report weekly sales trends and checked totals in Excel",
        "analyzed customer survey results in Excel and summarized Statistics for product teams",
        "built a SQL dashboard for campaign attribution and documented metric definitions",
        "used Python and Statistics to compare onboarding cohorts and explain uncertainty",
        "maintained Tableau reporting for regional sales and reconciled SQL source data",
        "created Excel forecasts from sales history and documented assumptions for managers",
        "wrote SQL queries for customer retention and visualized trends in Tableau",
        "analyzed product survey responses with Python and presented findings to the team",
        "built an Excel reporting model and checked Statistics for an advertising experiment",
        "used SQL and Python to investigate a change in weekly conversion rates",
    ]),
    ("Product Designer", "Figma, Prototyping, User research, Accessibility, Design systems", DESIGN, [
        "created Figma prototypes for an onboarding flow and ran User research sessions",
        "maintained Design systems components and documented Accessibility checks for forms",
        "used Prototyping to compare checkout layouts and summarized usability feedback",
        "built Figma designs for a reporting tool and tested keyboard Accessibility",
        "ran User research on search results and delivered annotated Figma screens",
        "documented Design systems patterns for a scheduling product",
        "created Prototyping plans for a mobile booking flow and recorded research findings",
        "reviewed Accessibility of a support portal and prepared Figma revisions",
        "used User research to prioritize improvements to a product comparison page",
        "built Figma prototypes and documented Design systems changes for a dashboard",
    ]),
    ("Quality Analyst", "Testing, Python, SQL, Playwright, Test planning", QUALITY, [
        "wrote Playwright Testing for checkout and documented Test planning for releases",
        "used Python to compare SQL results against expected invoice totals",
        "maintained browser Testing for a booking flow and documented reproducible defects",
        "created Test planning for a reporting release and verified SQL aggregates",
        "built Playwright checks for search filters and reviewed failed test runs",
        "used Python and Testing to validate CSV imports for an inventory tool",
        "maintained SQL test fixtures and documented Test planning for a data release",
        "wrote Playwright tests for account preferences and checked responsive layouts",
        "tested a support workflow and recorded Testing evidence for release review",
        "used Python to generate test cases and reviewed SQL outputs with developers",
    ]),
    ("Product Manager", "Roadmapping, User research, Metrics, Prioritization, Stakeholder communication", RESEARCH, [
        "used User research and Metrics to prioritize improvements to onboarding",
        "maintained Roadmapping for a reporting product and documented delivery milestones",
        "facilitated Prioritization of checkout improvements with Stakeholder communication",
        "reviewed Metrics for subscription retention and proposed a Roadmapping update",
        "ran User research on search behavior and documented Prioritization decisions",
        "coordinated Stakeholder communication for a booking release",
        "used Metrics and User research to evaluate a support feature pilot",
        "built a Roadmapping process for a small analytics product",
        "facilitated Prioritization workshops for a mobile product backlog",
        "summarized Metrics and Stakeholder communication for a product launch review",
    ]),
    ("Recruiting Specialist", "Sourcing, Interviewing, ATS, Stakeholder communication, Onboarding", HR, [
        "coordinated Interviewing and ATS updates for a technical hiring round",
        "planned Sourcing for operations roles and tracked candidate progress in an ATS",
        "documented Interviewing feedback and coordinated Onboarding handoffs",
        "managed Sourcing for analyst roles and shared updates through Stakeholder communication",
        "maintained ATS records and coordinated Interviewing schedules for a hiring panel",
        "created Onboarding checklists and tracked handoffs with hiring managers",
        "organized Interviewing guides and shared Sourcing progress with hiring teams",
        "used an ATS to monitor hiring stages and improve Stakeholder communication",
        "coordinated Sourcing and Interviewing for a graduate recruitment cohort",
        "supported Onboarding after offer acceptance and documented ATS milestones",
    ]),
    ("Market Research Analyst", "Survey design, Statistics, Excel, SQL, Reporting", RESEARCH, [
        "designed surveys using Survey design and summarized results in Excel",
        "used Statistics and SQL to compare customer survey segments",
        "prepared Reporting on competitor pricing and documented data limitations",
        "analyzed survey responses in Excel and presented findings to product teams",
        "used SQL to prepare research datasets and checked Statistics for survey trends",
        "created Reporting for a market sizing study and documented assumptions",
        "maintained Excel models for campaign research and reviewed Survey design",
        "compared customer groups using Statistics and prepared Reporting for managers",
        "used Survey design to refine a questionnaire and tracked response quality",
        "built SQL summaries for a pricing study and validated results in Excel",
    ]),
    ("Application Developer", "Java, SQL, Spring, Testing, Git", SOFTWARE, [
        "built a Java booking service with Spring and SQL and added Testing for reservations",
        "maintained a Java billing module and reviewed changes in Git",
        "used Spring and SQL to implement inventory reporting endpoints",
        "wrote Java tests for a scheduling application and documented results in Git",
        "maintained Spring services and added Testing for invoice calculations",
        "created SQL queries for a Java order-processing application",
        "built a Spring workflow for support tickets and reviewed Java changes in Git",
        "used Testing to validate Java changes in a customer portal",
        "maintained SQL mappings for a Spring application and reviewed Git changes",
        "delivered a Java reporting feature and documented Testing results for the team",
    ]),
]

EXPERTS = [
    ("Technical Hiring Partner", "Experienced", "Sourcing, Interviewing, ATS", "Coordinates engineering role briefs, interview panels and structured feedback for technical hiring rounds."),
    ("Early Careers Recruiter", "Associate", "Interviewing, Onboarding, ATS", "Organizes graduate hiring schedules, maintains application records and coordinates onboarding handoffs."),
    ("Talent Acquisition Lead", "Lead", "Sourcing, Stakeholder communication, Interviewing", "Works with hiring managers to define role criteria, review interview evidence and track hiring progress."),
    ("People Operations Partner", "Experienced", "Onboarding, ATS, Stakeholder communication", "Coordinates new-hire checklists, role expectations and early performance check-ins."),
]


def profiles():
    levels = ("Associate", "Intermediate", "Experienced", "Lead", "Intermediate", "Experienced", "Associate", "Intermediate", "Experienced", "Lead")
    result = []
    for group, (title, skills, source, projects) in enumerate(SPECIALTIES, 1):
        skill_list = skills.split(", ")
        for index, project in enumerate(projects):
            number = (group - 1) * 10 + index + 1
            level = levels[index]
            # Vary the recorded skills so the example reviews have different evidence gaps.
            listed = [skill for i, skill in enumerate(skill_list) if i != index % 5 or index % 3 == 0]
            summary = f"Fictional {level.lower()} {title}. Project example: {project}. Claimed skills: {', '.join(listed)}."
            result.append((f"candidate-{number:03}", "job seeker", title, level, ", ".join(listed), summary, source))
    for index, (title, level, skills, summary) in enumerate(EXPERTS, 1):
        result.append((f"expert-{index:03}", "hiring expert", title, level, skills, "Fictional profile. " + summary, HR))
    return result


SAMPLE_SCHEMA = """
CREATE TABLE IF NOT EXISTS sample_profiles(
    id TEXT PRIMARY KEY, kind TEXT NOT NULL, title TEXT NOT NULL, level TEXT NOT NULL,
    skills TEXT NOT NULL, summary TEXT NOT NULL, source_url TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS sample_rounds(owner TEXT PRIMARY KEY);
"""


def seed_profiles(db):
    rows = profiles()
    placeholders = ",".join(["(?,?,?,?,?,?,?)"] * len(rows))
    db.execute("INSERT INTO sample_profiles(id,kind,title,level,skills,summary,source_url) VALUES " +
               placeholders + " ON CONFLICT(id) DO NOTHING", tuple(value for row in rows for value in row))
