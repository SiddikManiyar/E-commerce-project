import os
from pathlib import Path
from urllib.parse import quote_plus

from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
INSTANCE_DIR = BASE_DIR / "instance"


def _sqlite_uri() -> str:
    INSTANCE_DIR.mkdir(parents=True, exist_ok=True)
    return f"sqlite:///{INSTANCE_DIR / 'smart_attendance.db'}"


def _mysql_uri() -> str:
    host = os.getenv("MYSQL_HOST", "127.0.0.1")
    port = os.getenv("MYSQL_PORT", "3306")
    user = quote_plus(os.getenv("MYSQL_USER", "attendance_user"))
    password = quote_plus(os.getenv("MYSQL_PASSWORD", "attendance_pass"))
    database = os.getenv("MYSQL_DATABASE", "smart_attendance_db")
    return f"mysql+pymysql://{user}:{password}@{host}:{port}/{database}"


def _mysql_available() -> bool:
    try:
        import pymysql

        conn = pymysql.connect(
            host=os.getenv("MYSQL_HOST", "127.0.0.1"),
            port=int(os.getenv("MYSQL_PORT", "3306")),
            user=os.getenv("MYSQL_USER", "attendance_user"),
            password=os.getenv("MYSQL_PASSWORD", "attendance_pass"),
            database=os.getenv("MYSQL_DATABASE", "smart_attendance_db"),
            connect_timeout=5,
        )
        conn.close()
        return True
    except Exception:
        return False


def resolve_database_uri() -> tuple[str, str]:
    """Return (uri, backend_name) where backend is 'mysql' or 'sqlite'."""
    use_sqlite = os.getenv("USE_SQLITE", "").lower() in ("1", "true", "yes")
    auto_fallback = os.getenv("AUTO_FALLBACK_SQLITE", "true").lower() in ("1", "true", "yes")

    if use_sqlite:
        return _sqlite_uri(), "sqlite"

    if _mysql_available():
        return _mysql_uri(), "mysql"

    if auto_fallback:
        print(
            "[WARN] MySQL connection failed. Using SQLite (instance/smart_attendance.db).\n"
            "       To use MySQL: set MYSQL_ROOT_PASSWORD in .env, then run:\n"
            "         python scripts/setup_mysql.py\n"
            "         python scripts/init_db.py\n"
            "       Then set USE_SQLITE=false in .env"
        )
        return _sqlite_uri(), "sqlite"

    return _mysql_uri(), "mysql"


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key")
    MYSQL_HOST = os.getenv("MYSQL_HOST", "127.0.0.1")
    MYSQL_PORT = os.getenv("MYSQL_PORT", "3306")
    MYSQL_USER = os.getenv("MYSQL_USER", "attendance_user")
    MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "attendance_pass")
    MYSQL_DATABASE = os.getenv("MYSQL_DATABASE", "smart_attendance_db")

    SQLALCHEMY_DATABASE_URI, DATABASE_BACKEND = resolve_database_uri()
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {"pool_pre_ping": True}
