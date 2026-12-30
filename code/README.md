# UTSA Women's Soccer Analytics

## Project Description

UTSA Women's Soccer Analytics is a relational database application designed to explore the historical performance of the UTSA women's soccer team from 2020 through 2026.

The application integrates official match results, team statistics, individual player statistics, historical rosters, and competition records. One of its main objectives is to analyze UTSA's performance before and after its transition from Conference USA to the American Conference in 2023.

## Dataset Overview

| Description | Records |
|---|---:|
| Seasons | 7 |
| Teams | 47 |
| Players | 104 |
| Official Matches | 129 |
| Competitions | 6 |
| Competition Editions | 20 |
| Player Match Records | 2,391 |
| Team Match Records | 258 |
| Database Tables | 15 |
| Total Database Tuples | 3,324 |

The dataset focuses exclusively on official UTSA matches. Individual player statistics are available for UTSA players only, while collective match statistics are available for both participating teams.

## Technologies

- PostgreSQL
- Python
- Psycopg2
- Streamlit
- Pandas
- Altair
- Python-dotenv
- Streamlit Option Menu
- HTML and CSS

## Installation and Execution

### Step 1: Install dependencies

Open a terminal inside the `code` directory and execute:

```bash
pip install -r requirements.txt
```

### Step 2: Create the database

Using PostgreSQL or pgAdmin, create a database named:

```sql
CREATE DATABASE utsa_soccer;
```

Connect to the newly created database before proceeding.

### Step 3: Initialize the database schema

Open and execute `schema.sql` using the pgAdmin Query Tool connected to `utsa_soccer`.

This script creates the relational database structure, including primary keys, foreign keys, constraints, and indexes.

**Warning:** Executing this script again removes and recreates the existing project tables.

### Step 4: Insert the dataset

Open and execute `insertion.sql` in the same database.

This script populates all 15 tables with the project's historical dataset.

### Step 5: Configure the database connection

Create a copy of `.env.example` named `.env` and configure the PostgreSQL credentials:

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=utsa_soccer
DB_USER=postgres
DB_PASSWORD=your_password_here
```

Replace the password with your local PostgreSQL password. Adjust the other connection parameters if necessary.

### Step 6: Launch the application

From the `code` directory, execute:

```bash
streamlit run project.py
```

The application should open automatically in the browser. The default local address is:

```text
http://localhost:8501
```

## Application Features

| Module | Description |
|---|---|
| Overview | Historical performance, season summaries, conference transition, and leading contributors. |
| Team | Attacking, defensive, shooting, and disciplinary statistics. |
| Players | Historical rosters, individual rankings, player profiles, and contextual performance. |
| Matches | Match filtering, scoreboards, comparative statistics, and individual match records. |
| Opponents | Opponent rankings, head-to-head records, and accumulated statistical comparisons. |
| Competitions | Official competition history, championships, postseason results, and performance analysis. |
| Management | Update player profiles and season-specific roster information. |

The application provides graphical interactions that execute parameterized SQL queries involving joins, grouping, aggregation, and updates without requiring users to write SQL.

## Project Structure

```text
code/
├── project.py
├── config.py
├── requirements.txt
├── README.md
├── .env.example
├── schema.sql
├── insertion.sql
├── .streamlit/
├── assets/
│   ├── logos/
│   └── styles/
├── database/
├── repositories/
├── services/
├── components/
├── utils/
└── views/
    └── players/
```

The application separates database connectivity, SQL queries, analytical processing, reusable visual components, and presentation logic.

## Data Sources

The historical dataset was collected primarily from official UTSA Athletics resources, including:

- Season schedules
- Match box scores
- Official game books
- Historical team rosters
- Season statistics
- Conference standings and postseason results

Official athletic website: https://goutsa.com/

Team logos are local graphical assets used for visual identification.

## Data Considerations

The application preserves missing or unavailable statistics rather than replacing them with artificial zeros. Historical differences in document formats affect the availability of certain individual statistics, particularly playing minutes and fouls.

Penalty shootout results are stored separately from match scores. Conference comparisons are descriptive and should not be interpreted as evidence of a causal relationship between conference membership and team performance.

The database prioritizes authentic historical records. Consequently, naturally small entities, such as seasons and competitions, contain fewer than 100 records.

## Author

Alan Eduardo Alvarado

The University of Texas at San Antonio

Fall 2026

Academic Database Management Project