# Case study — turning fragmented soccer records into a relational analytics system

**Role:** Individual project author and developer  
**Context:** UTSA, Large Scale Database Management Systems, Fall 2026  
**Deliverable:** PostgreSQL database and modular Streamlit application

## Problem and requirements

Historical collegiate soccer data is distributed across season schedules, game books, box scores, rosters and statistical reports. Layouts and coverage change over time. My goal was to consolidate official records into a model that supports comparisons across teams, matches, seasons and players, while respecting the meaning and limitations of the source data.

I initially scoped 2023–2026 and expanded coverage to 2020–2026, adding historical context for the 2023 move from Conference USA to the American Conference. The project used a real dataset rather than artificially increasing relational table counts to satisfy coursework requirements. Streamlit was the course-required interface.

## Decisions and trade-offs

| Challenge | Decision |
|---|---|
| Different historical PDF formats and duplicate documents | Use layout-specific parsers, standardized names/dates and quality-based duplicate selection. |
| Seasonal roster changes | Separate stable player identities from season-specific roster membership and staff roles. |
| Incomplete or ambiguous official statistics | Keep unknown values NULL; reconcile against available evidence rather than guessing. |
| Opponents had incomplete individual records | Keep both teams' collective match statistics; include individual appearances only for UTSA. |
| Neutral sites and penalty shootouts | Model match designation and shootout goals independently of regulation match goals. |
| An academic 100-row-per-table target | Use authentic 2020–2026 records; only five of 15 tables reached 100 rows. Preserve domain meaning rather than padding lookup tables. |

## Implementation

I designed the conceptual Chen ER model, mapped it to a 15-table relational schema, wrote acquisition and cleaning code, generated dependency-ordered SQL, and built a layered application using Streamlit, services, repositories and PostgreSQL. The database uses keys, constraints, indexes and additional cross-row checks. The query layer uses parameterized SQL for user selections. The app supports filtering, comparative charts, detailed match statistics, roster views and controlled editing.

The acquisition notebook is exploratory and contains intermediate experiments; the portfolio includes selected original code cells with provenance, not a fabricated production ETL service. [Acquisition details](../data_pipeline/README.md).

## Outcomes and evidence

The academic dataset contains 129 completed official matches, 47 teams, 104 UTSA players, 2,391 player appearances, and 3,324 total rows. An independent offline verification of the submitted SQL reproduced these counts and core relationship checks.

![Historical chart excerpt from the original presentation](images/historical-results.png)

Examples from the original dataset: home wins were 36/64 (56.25%), away wins 15/55 (27.27%), and neutral-site wins 7/10 (70%). The sample sizes differ; these are descriptive statistics, not evidence of causal venue effects. Against Rice, the recorded results were 3 wins, 1 draw and 6 losses across 10 matches. These examples illustrate analytical queries, not claims of improved team performance.

## Limitations and next steps

- The source record is incomplete in some years. Missing individual minutes in 2020 and fouls in 2022 should not be treated as zero.
- This was a course project, not a production or real-time scouting platform. No performance, deployment or business-impact metrics were measured.
- A future iteration could make ingestion deterministic, add parser tests for each layout, externalize source manifests, and implement authenticated management. These are recommendations, not delivered capabilities.
- The original application loads the real historical SQL snapshot. Raw source documents are referenced rather than duplicated, and the complete exploratory notebook is available with outputs cleared.

## Individual contribution and AI

I completed the project individually and made the final technical decisions. AI assisted front-end development, code and debugging. The [original contribution statement](contributions.pdf) and [final report](report.pdf) document the academic work.
