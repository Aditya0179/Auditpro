# AuditPro

AuditPro is a local Streamlit application for organising audit and assurance work. It stores working records in a local SQLite database named `auditpro.db`.

## Features

- **Overview:** illustrative sample dashboard.
- **Clients & Engagements:** register clients, create audit engagements, and update engagement status.
- **Risk Assessment:** record inherent/residual risk scores, controls, risk statuses, a heatmap, and CSV export.
- **Audit Programme:** create engagement-linked procedures, assign owners/due dates, track progress and results.
- **Evidence Register:** log evidence requests/items, storage references, and review status. The app records references, not the evidence files.
- **Audit Findings:** document findings, related risks, recommendations, owners, due dates, responses, and remediation status.
- **Financial Analytics:** enter engagement-linked financial snapshots and review basic ratios/trends.
- **Reports & Exports:** download registers as CSV files or a ZIP archive.

## Run on Windows

1. Install Python 3.9 or later.
2. Open PowerShell in this folder.
3. Create and activate a virtual environment, then install requirements:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

4. Start AuditPro:

```powershell
streamlit run app.py
```

5. Open the Local URL printed by Streamlit, usually `http://localhost:8501`. Keep the terminal open while using the app; press `Ctrl+C` to stop it.

## Data and backups

The app creates `auditpro.db` in its current working directory on first run. Keep this database in the same folder when restarting the app. It is intentionally excluded from Git because it can contain confidential client and audit records. Back it up separately in a secure location. The `venv` folder is also local and excluded; recreate it with the commands above.

The Overview uses illustrative figures. All user-entered operational data is stored locally in SQLite. Evidence files themselves are not uploaded or stored by the app; only their descriptions and references are recorded.
