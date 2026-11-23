# Legacy PySide6 application

This directory contains the original desktop application that was replaced by
the FastAPI web application in `app/`.

It is kept for reference only:

- It targets the original `records_db` database through hard-coded root
  credentials in `core/database.py`.
- It contains known defects (reference-number generation, session mismatch on
  forwarding, overdue counts hard-coded to zero).
- `setup_passwords.py` resets passwords in bulk and must never be run.
- Do not run these files against `records_db_v2`.

The verified pre-migration copy of the original source and database is stored
in `backups/`.
