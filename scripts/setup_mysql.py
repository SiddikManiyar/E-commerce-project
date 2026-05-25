"""Create MySQL database and attendance_user. Requires root credentials."""
import getpass
import os
import sys
from pathlib import Path

import pymysql
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

HOST = os.getenv("MYSQL_HOST", "127.0.0.1")
PORT = int(os.getenv("MYSQL_PORT", "3306"))
DB = os.getenv("MYSQL_DATABASE", "smart_attendance_db")
APP_USER = os.getenv("MYSQL_USER", "attendance_user")
APP_PASS = os.getenv("MYSQL_PASSWORD", "attendance_pass")
ROOT_USER = os.getenv("MYSQL_ROOT_USER", "root")
ROOT_PASS = os.getenv("MYSQL_ROOT_PASSWORD")


def _run_setup(conn):
    statements = [
        f"CREATE DATABASE IF NOT EXISTS `{DB}`",
        f"CREATE USER IF NOT EXISTS '{APP_USER}'@'localhost' IDENTIFIED BY '{APP_PASS}'",
        f"CREATE USER IF NOT EXISTS '{APP_USER}'@'127.0.0.1' IDENTIFIED BY '{APP_PASS}'",
        f"GRANT ALL PRIVILEGES ON `{DB}`.* TO '{APP_USER}'@'localhost'",
        f"GRANT ALL PRIVILEGES ON `{DB}`.* TO '{APP_USER}'@'127.0.0.1'",
        "FLUSH PRIVILEGES",
    ]
    with conn.cursor() as cur:
        for stmt in statements:
            try:
                cur.execute(stmt)
            except pymysql.err.OperationalError as e:
                if e.args[0] == 1396:
                    continue
                raise
    conn.commit()


def main():
    global ROOT_PASS
    if not ROOT_PASS:
        ROOT_PASS = getpass.getpass(f"MySQL root password for '{ROOT_USER}': ")

    last_error = None
    for host in ("127.0.0.1", "localhost"):
        try:
            conn = pymysql.connect(
                host=host,
                port=PORT,
                user=ROOT_USER,
                password=ROOT_PASS,
            )
            _run_setup(conn)
            conn.close()
            print(f"OK: MySQL ready via {host} — db '{DB}', user '{APP_USER}'")
            print("Next: python scripts\\bootstrap.py")
            return
        except pymysql.err.OperationalError as e:
            last_error = e
            continue

    print(f"Could not connect as root: {last_error}")
    print("\nManual fix — MySQL Workbench or CLI:")
    print("  source database/setup_user.sql")
    sys.exit(1)


if __name__ == "__main__":
    main()
