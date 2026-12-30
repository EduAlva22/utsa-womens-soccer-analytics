# Acquisition and validation — original notebook evidence

The archives contained two copies of the same 258-cell exploratory notebook: `webscrapping/Untitled.ipynb` and its checkpoint. Their cell sources were identical. The excerpts below preserve selected original cell source verbatim, in original relative order, with zero-based source indices, and remove execution outputs and metadata.

| Notebook | Evidence |
|---|---|
| [Discovery and formats](01_discovery_and_formats.ipynb) | Official season schedule links, game-book selection, download loop, local inventory and PDF format classification |
| [Parsing and reconciliation](02_parsing_and_reconciliation.ipynb) | Name/date cleaning, multiple PDF layouts, player and goalkeeper parsing, duplicates and quality scoring, roster/calendar reconciliation |
| [Validation and SQL generation](03_validation_and_sql_generation.ipynb) | Designation rules, cards, missingness, roster and participation checks, ordered table serialization |

[Source manifest](source_manifest.csv) contains discovered public URLs (not the document contents). A URL inventory is broader than the final dataset; do not equate link counts with completed matches.

## How the academic process worked

1. Discover season schedules, box-score links and game books from official UTSA Athletics pages.
2. Collect available documents locally and classify differences in historical layouts (including NCAA LiveStats and WMT-style records).
3. Parse team and individual statistics using Python/PyMuPDF and Pandas; use roster and season records to reconcile identities and match metadata.
4. Normalize team names, dates and identifiers; rank duplicate sources by extracted coverage; keep validated records.
5. Resolve missing goalkeeper playing time only when a corresponding source value is available. Check cards, score consistency, the two participants and seasonal roster membership.
6. Serialize the relational tables in foreign-key order and synchronize identity sequences.

These are **historical excerpts, not a runnable end-to-end pipeline**: intermediate variables, original documents and experiments are intentionally absent. Some early helpers convert a dash to zero; that behavior must be reviewed per source/field before reuse. The final SQL retains documented NULLs. Do not run the download cells without reviewing provider terms, access permissions and rate limits. No scraping has been rerun during portfolio preparation.

The [complete original exploration](original-exploration.ipynb) contains all 258 original cell sources, in order, with execution outputs cleared. Raw source documents remain in the supplied archive; the original historical SQL is available in code/insertion.sql. The historical app can be run without rerunning the notebook.
