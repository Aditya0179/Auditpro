# AuditPro

AuditPro is a browser-based audit and assurance workspace hosted with GitHub Pages.

## Open the live app

**[Launch AuditPro](https://aditya0179.github.io/Auditpro/)**

## Features

- **Overview:** current counts for clients, engagements, risks, procedures, and findings.
- **Clients & Engagements:** create clients and linked audit assignments; update engagement status.
- **Risk Assessment:** score inherent and residual risk, record controls and owners, view a heatmap, and track status.
- **Audit Programme:** add procedures, assign owners and due dates, and track progress.
- **Evidence Register:** record evidence requests, references, providers, collection dates, and review status.
- **Audit Findings:** document condition, criteria, root cause, impact, recommendations, ownership, and remediation status.
- **Financial Analytics:** capture financial snapshots and calculate basic operating profit and current ratio indicators.
- **Reports & Exports:** download each register as CSV or back up and restore all records as JSON.

## Data storage and privacy

This is a static site. Records are stored in local storage in the browser that you use; they are not sent to a server, shared with other users, or synchronised between your devices. Use **Reports & Exports** regularly to download a JSON backup. Clearing browser storage can erase the records. Do not store confidential client or audit information in this public demo.

The earlier Streamlit edition stored data in a local SQLite database. That database is not connected to this browser edition and was not uploaded to GitHub. To transfer records manually, export a CSV from the old app and enter the records here; CSV import is not currently available.

## Run locally

Open `index.html` in a modern browser. No Python installation or server is required.

## Hosting

GitHub Pages publishes this repository as a static site from the repository root. The deployment workflow is in `.github/workflows/pages.yml`; each push to `main` publishes the updated site.
