# funding-tracker

Track research funding proposals and deadlines (NSF, DARPA, industry programs).

## Run

    python3 -m http.server 8000

Then open http://localhost:8000. It can also be hosted with GitHub Pages.

## Data

- Proposals are saved in your browser's local storage. They are not shared between people or devices; use Export CSV for backups.
- Funding opportunities are in `opportunities.json`. They were checked on December 20, 2026 and do not update automatically. Some come from third-party listings, so confirm dates with the sponsor.

## Importing from Grants.gov

`python3 scripts/import_grants.py` adds open and forecasted calls from NSF, DARPA, Army, Navy, Air Force (USAF), DHA and DMEA to `opportunities.json`. Hand-written entries are kept.

The "Import funding opportunities" GitHub Action runs it every Monday, or on demand from the Actions tab. It must be on the default branch. Company programs are still added by hand.
