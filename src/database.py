import os
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker


def get_database_url() -> str:
    environment = os.getenv("APP_ENV", "sqlite").strip().lower()
    if environment == "mysql":
        url = os.getenv("MYSQL_DATABASE_URL")
        if not url:
            raise RuntimeError(
                "Configure MYSQL_DATABASE_URL, por exemplo: "
                "mysql+pymysql://usuario:senha@host:3306/sup_gas"
            )
        return url

    sqlite_path = Path(os.getenv("SQLITE_DATABASE_PATH", "sup_gas.sqlite3"))
    return f"sqlite:///{sqlite_path}"


DATABASE_URL = get_database_url()

engine_options = {}
if DATABASE_URL.startswith("sqlite"):
    engine_options["connect_args"] = {"check_same_thread": False}

engine = create_engine(DATABASE_URL, pool_pre_ping=True, **engine_options)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
