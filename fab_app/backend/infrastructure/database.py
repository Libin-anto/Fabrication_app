import os
import sys
from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.orm import sessionmaker

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    print(
        "\n[FATAL] DATABASE_URL environment variable is not set.\n"
        "The backend cannot start without a database connection.\n"
        "Set DATABASE_URL to your Supabase PostgreSQL connection string in Render.\n",
        file=sys.stderr,
    )
    sys.exit(1)

# Force psycopg2 (from psycopg2-binary) regardless of whether the URL uses
# 'postgres://', 'postgresql://', or '+psycopg', and strip Supabase's pgbouncer param.
_url = make_url(DATABASE_URL.strip())
if _url.drivername in ("postgres", "postgresql", "postgres+psycopg", "postgresql+psycopg"):
    _url = _url.set(drivername="postgresql+psycopg2")
if "pgbouncer" in _url.query:
    _url = _url.difference_update_query(["pgbouncer"])
DATABASE_URL = _url.render_as_string(hide_password=False)

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
