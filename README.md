# UTSA Women's Soccer Analytics

**Historical soccer analytics using a relational database and an interactive application.**  
Alan Eduardo Alvarado · MS in Information Technology, UTSA · CS 5493, Fall 2026

An individual academic project that consolidates fragmented official athletics records into PostgreSQL and makes historical results, team statistics, opponents, competitions and player appearances accessible through Streamlit.

| Historical dataset (2020–2026) | Count |
|---|---:|
| Seasons | 7 |
| Completed official matches | 129 |
| Teams | 47 |
| UTSA players | 104 |
| Player appearances | 2,391 |
| Team-match records | 258 |
| Relational tables | 15 |
| Total rows | 3,324 |

![Original match statistics panel](docs/images/historical-match-statistics.png)

## Features

- **Overview and team:** season and era performance, including the 2023 conference transition.
- **Players and matches:** individual contributions, rosters and match statistics.
- **Opponents and competitions:** head-to-head results and competition editions.
- **Management:** update player and seasonal roster attributes in a local environment.

**Stack:** Python · PostgreSQL · Streamlit · Pandas · Altair · Psycopg2 · HTML/CSS. Acquisition: Requests, Beautiful Soup, PyMuPDF, Pandas and Jupyter.

Official schedules and historical documents → extraction and reconciliation → SQL generation → PostgreSQL → repositories and services → Streamlit.

The relational design separates player identity from seasonal membership, team statistics from individual appearances, and competitions from annual editions. Unknown source statistics remain NULL.

![Original conceptual ER model](docs/images/er-diagram.png)

## Project evidence

| Artifact | Purpose |
|---|---|
| [Case study](docs/case-study.md) | Problem, technical decisions and outcomes |
| [Report](docs/report.pdf) | Complete original academic report |
| [Presentation](docs/presentation.pdf) | All eight original slides |
| [ER diagram](docs/ER_diagram.pdf) | Original design |
| [Contributions and AI disclosure](docs/contributions.pdf) | Original statement |
| [Acquisition notebooks](data_pipeline/README.md) | Original exploration and selected code excerpts |
| [Data validation](docs/validation.md) | Historical counts and verification scope |
| [Sources and attribution](docs/data-sources.md) | Data sources, assets and publication considerations |

## Local installation

Prerequisites: PostgreSQL, Python 3.13 recommended, pip. From the repository root:

```bash
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r code/requirements.txt
```

Create a dedicated local database and non-superuser role using your PostgreSQL administrator account:

```bash
createuser --pwprompt utsa_local
createdb -O utsa_local utsa_soccer
psql -U utsa_local -h localhost -d utsa_soccer -v ON_ERROR_STOP=1 -f code/schema.sql
psql -U utsa_local -h localhost -d utsa_soccer -v ON_ERROR_STOP=1 -f code/insertion.sql
# Optional read-only checks:
psql -U utsa_local -h localhost -d utsa_soccer -v ON_ERROR_STOP=1 -f sql/validate.sql
```

Alternatively, create the database and role using pgAdmin and run schema.sql and insertion.sql, in order, against that database. **The schema drops existing project tables; use a new database.** Copy `code/.env.example` to `code/.env`, set DB_USER to utsa_local and DB_PASSWORD to your local password (adjust host/port/name as necessary). Never commit .env.

```bash
cd code
python -m streamlit run project.py --server.address 127.0.0.1
```

Open the localhost URL shown in the terminal. The original management module can edit records and has no authentication, so use this application locally only. The original academic dependency pins and app remain unchanged; native PostgreSQL/Streamlit execution is not verified in this review environment.

## Repository layout

```text
code/          Original application, configuration template and SQL
data_pipeline/ Original notebook sources, selected excerpts and source manifest
docs/          Complete academic PDFs, case study, validation, images, attribution
sql/           Optional read-only checks
```

The original archive contained two byte-identical copies of insertion.sql; the canonical copy is retained under code/. Raw athletics documents are not duplicated here. The app uses authentic historical records, not synthetic fixtures.

## Authorship

Independent academic work; not affiliated with or endorsed by UTSA Athletics or other universities. I developed the project individually, with AI support for development and debugging as disclosed in the original contribution statement. University marks and third-party visuals remain the property of their respective owners. See [sources and attribution](docs/data-sources.md). This package is for private local review before publication; no blanket third-party redistribution license is asserted.
