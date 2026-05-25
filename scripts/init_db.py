"""Create MySQL tables. Run after MySQL is running."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import create_app, db

app = create_app()

with app.app_context():
    db.create_all()
    print("MySQL tables created successfully.")
