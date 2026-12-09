# Customs Bonds Management System
**Aduana Aérea Principal de Valencia — Revenue Department (Recaudación)**
*Application project — Systems Analysis (IUTEPI)*

Desktop application in Python (Tkinter + SQLite) to register, classify and monitor **customs bonds** in a government customs office. Designed for a **closed environment**: limited office hardware, no internet connection, strict data-integrity requirements.

## Features

1. **Automatic expiry alerts**
   On startup, the system queries the database and displays a panel with every bond expiring within the **next 30 days**, together with the company's contact data, so notifications can be sent in time.

2. **Company directory (contact management)**
   Centralizes company data (RIF, name, phone, email). Data is normalized: a company **must be registered** before any bond can be scheduled for it, avoiding duplicates and inconsistencies.

3. **Bond management**
   - Scheduling with **automatic 1-year expiry calculation**.
   - Classification by status (*Vigente* / active, *Traslado* / transferred, *Vencida* / expired, etc.).
   - **Insured amount** and free-text **notes** for administrative precision.

## Data integrity (enforced at the SQLite engine level)

- **WAL journal mode** — protects the `.db` file against corruption on power loss or forced shutdowns.
- **Audit trail** — every record stores an exact `CURRENT_TIMESTAMP`.
- **FK `RESTRICT`** — a company with bond history cannot be deleted, preserving the historical archive.
- **`CHECK` constraints** — malformed dates and incomplete RIFs are rejected by the engine.
- **Indexes** on dates and RIF keep CPU/memory usage minimal on office hardware.

## Files

| File | Purpose |
|---|---|
| `database.py` | Backend: connection, table creation with integrity constraints, CRUD queries |
| `main.py` | Frontend: Tkinter GUI — forms, tables, alerts panel |
| `fianzas_aduana.db` | Auto-generated on first run (local, single-file database) |

## Getting started

Requires only Python 3.8+ (Tkinter and sqlite3 are standard library — no external dependencies).

```bash
python main.py
```

The database file is created automatically on first run. **No real data is committed to this repository** — production data lives only on the office machine.

## License

MIT — see [LICENSE](LICENSE).
