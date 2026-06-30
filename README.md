# Course Management System (CMS)

A Streamlit-based course management portal backed by MySQL, with separate dashboards for students and admins.

## Tech stack

- Streamlit (frontend/UI)
- MySQL (`mysql-connector-python`)
- python-dotenv for local config

## Project structure

```
.
├── app.py                  # Main entry point (login + routing)
├── pages/
│   ├── admin_dashboard.py
│   ├── student_dashboard.py
│   └── signup.py
├── db_backend/
│   ├── connection.py        # DB connection (reads creds from .env)
│   ├── auth_ops.py
│   ├── admin_ops.py
│   └── student_ops.py
├── schema.sql               # MySQL schema to set up the database
├── seed_admins.py           # Script to seed initial admin accounts
├── test_backend.py
├── test_connection.py
└── DM_Proj_Finale.pdf       # Project report
```

## Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Set up MySQL and load the schema:
   ```bash
   mysql -u root -p < schema.sql
   ```
3. Copy the env template and fill in your local DB credentials:
   ```bash
   cp .env.example .env
   ```
4. (Optional) Seed initial admin accounts:
   ```bash
   python seed_admins.py
   ```
5. Run the app:
   ```bash
   streamlit run app.py
   ```

## Notes

- Database credentials are read from `.env` (gitignored) via `python-dotenv` — never commit real credentials.
- `seed_admins.py` creates demo admin accounts with placeholder passwords; change these before any real/shared deployment.
