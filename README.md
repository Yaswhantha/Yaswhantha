# CustomTkinter Inventory Management Dashboard

A desktop **Inventory Management Dashboard** built with `customtkinter`.

## Features
- Sidebar navigation layout (dashboard style)
- Inventory form to add/update/delete items
- Search/filter bar over inventory table
- Live KPI cards:
  - Total item records
  - Total stock units
  - Total inventory value
  - Low-stock alerts

## Run locally
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

## Notes
- Data is stored in memory while the app is running.
- You can extend it with SQLite or CSV export/import next.
