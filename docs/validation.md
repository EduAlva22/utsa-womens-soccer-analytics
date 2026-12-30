# Validation and reproducibility

## Historical academic snapshot

The report, slides, contribution statement and submitted insertion SQL agree on the final 2020–2026 scope. Counts below were independently recomputed using an in-memory SQLite-compatible copy of the PostgreSQL DDL and inserts; PostgreSQL identity syntax, regular-expression checks and sequence synchronization required compatibility adjustments. This is an offline data check, not a native PostgreSQL integration test.

| Table | Rows | Table | Rows |
|---|---:|---|---:|
| team | 47 | season | 7 |
| location | 33 | stadium | 40 |
| player | 104 | staff | 17 |
| roster | 7 | competition | 6 |
| competition_edition | 20 | matches | 129 |
| includes_player | 203 | has_staff | 42 |
| competes_in | 20 | plays_in | 258 |
| participates_in | 2,391 | **Total** | **3,324** |

Five of 15 tables have at least 100 rows. This is deliberately disclosed rather than claiming full compliance with the assignment threshold.

Checks found zero foreign-key violations, zero matches with an invalid participant count or UTSA absence, zero invalid home/away/neutral pairs, zero missing corresponding UTSA season rosters, zero player appearances outside the matching UTSA roster, and no duplicate date/opponent pairs or missing match scores.

Known incomplete data: 125 player appearance minute values are missing (2020); 930 fouls values are missing (2022). 144 goalkeeper-minute values are populated. These are source-data limitations, not claims of complete coverage.

Goals by season (2020–2026): 9, 28, 39, 20, 21, 27, 26.

## Local review edition

The original schema, historical inserts, application modules, configuration template, logos and academic PDFs are restored without code modifications. Read-only SQL checks in [validate.sql](../sql/validate.sql) are optional. The earlier offline integrity verification remains applicable because both original SQL files are unchanged. Native PostgreSQL execution and interactive Streamlit testing have not been performed in this review environment.

For local testing, create a disposable PostgreSQL database, run the schema and original historical inserts, and start Streamlit. Management is an original feature without authentication: use localhost only and do not deploy it unchanged as a public writable service.
