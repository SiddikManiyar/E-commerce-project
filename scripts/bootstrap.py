"""One-shot setup: MySQL (optional) -> tables -> seed -> ready to run."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from dotenv import load_dotenv

load_dotenv(ROOT / ".env")


def run_script(name: str) -> bool:
    path = ROOT / "scripts" / name
    print(f"\n--- {name} ---")
    result = subprocess.run([sys.executable, str(path)], cwd=ROOT)
    return result.returncode == 0


def main():
    print("Smart Attendance Predictor — bootstrap")
    print(f"Project: {ROOT}")

    use_sqlite = __import__("os").getenv("USE_SQLITE", "").lower() in ("1", "true", "yes")
    root_pass = __import__("os").getenv("MYSQL_ROOT_PASSWORD")

    if not use_sqlite and root_pass:
        if not run_script("setup_mysql.py"):
            print("MySQL setup failed. Continuing with SQLite fallback if enabled.")

    from app import create_app, db
    from app.config import Config

    app = create_app()
    with app.app_context():
        db.create_all()
        print(f"Tables OK ({Config.DATABASE_BACKEND})")

    if not run_script("seed_data.py"):
        sys.exit(1)

    print("\n=== Bootstrap complete ===")
    print("Start app:  python run.py")
    print("Open:       http://127.0.0.1:5000")


if __name__ == "__main__":
    main()
