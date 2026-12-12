"""Start only the PostgreSQL container needed by a host-run backend."""
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy.engine import URL, make_url

load_dotenv(Path("backend/.env"), override=True)
raw = os.getenv("DATABASE_URL")
url = make_url(raw) if raw else URL.create(
    "postgresql", username=os.getenv("DB_USER", "postgres"), password=os.getenv("DB_PASS"),
    host=os.getenv("DB_HOST", "localhost"), port=int(os.getenv("DB_PORT", "5432")),
    database=os.getenv("DB_NAME", "voyageai"),
)
if url.host not in ("localhost", "127.0.0.1"):
    print("Using the configured database. Skipping local PostgreSQL.", flush=True)
    sys.exit(0)

# Pass connection settings to Compose without printing credentials or putting them in argv.
os.environ.update(DEV_DB_USER=url.username or "postgres", DEV_DB_PASSWORD=url.password or "",
                  DEV_DB_NAME=url.database or "voyageai", DEV_DB_PORT=str(url.port or 5432))
os.execvp("docker", ["docker", "compose", "-f", "docker-compose.dev.yml", "--progress", "plain",
                     "up", "-d", "--wait", "--wait-timeout", "45", "db"])
