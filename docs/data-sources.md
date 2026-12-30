# Data provenance and asset attribution

Primary data source: [UTSA Athletics](https://goutsa.com/) — official schedules, game books, box scores, rosters and season statistics (2020–2026). See the [source URL manifest](../data_pipeline/source_manifest.csv) and [original notebook evidence](../data_pipeline/README.md).

The original historical records are retained in code/insertion.sql. They were collected, normalized, reconciled and structured in an independently designed relational database for an academic project. The raw source PDFs are not duplicated. No new scraping was performed during this revision.

## Visual assets

The 46 original logo PNGs are unchanged. The original [asset source manifest](../code/assets/logos/sources.csv) records 39 logo sources from ESPN's CDN. Seven image IDs (1, 4, 11, 13, 30, 45, 46) have no source URL in that manifest; their exact acquisition URL is not confirmed. University marks identify teams, not sponsorship or endorsement. The complete original presentation, report and diagrams retain their original illustrations and design.

## Terms and public release

- [U.S. Copyright Office: automated databases](https://www.copyright.gov/register/tx-databases.html): individual facts are distinct from copyrightable original expression and compilation.
- [UTSA Athletics privacy policy](https://goutsa.com/news/2018/05/01/privacy-policy): located, but does not establish a dataset redistribution license. No explicit permission for redistributing the full set was confirmed.
- [UTSA brand policy](https://www.utsa.edu/hop/chapter4/4.22.html) and [brand guidelines](https://www.utsa.edu/marcomstudio/resources/style-guides/brand-guidelines/logo.html): university marks are subject to brand and approval requirements.
- [ESPN terms of use](https://support.espn.com/hc/en-us/articles/360035445091-Terms-of-Use) point to [Disney's general U.S. terms](https://disneytermsofuse.com/english/), which restrict copying, redistribution and automated extraction of its products. A logo source URL and noncommercial purpose do not by themselves establish redistribution permission.

The original assets and data are preserved in this **private local review package**, not cleared for public redistribution. Before making the repository public, resolve permissions or use the original app's existing text fallback for any logo without appropriate rights. Review the full presentation's third-party visual elements and public athlete fields as well. This is a limited source and terms review, not a legal determination. No open-source license is assigned on behalf of third parties.

## Credentials and local use

The original .env.example contains a placeholder password; the app obtains credentials from environment variables. No real secrets were identified during the prior static review. The original code is unchanged. Keep your real .env outside version control; use a dedicated local database role. The original management interface can modify the database without authentication; do not expose it to the Internet in this form.
