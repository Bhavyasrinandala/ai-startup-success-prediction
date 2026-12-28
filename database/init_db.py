"""Standalone database initialization script."""

from database.connection import ACTIVE_DB_BACKEND, check_db_status, init_database

if __name__ == "__main__":
    ok = init_database()
    connected, status_msg = check_db_status()
    print(f"Database init={ok}, backend={ACTIVE_DB_BACKEND}, status={status_msg}")
