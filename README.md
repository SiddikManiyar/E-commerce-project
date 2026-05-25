# Smart Attendance Predictor (MySQL Edition)

A full-stack **Smart Attendance Predictor** that stores all data in **MySQL**, uses **machine learning** to predict student outcomes (pass / at-risk / fail), and generates PDF reports.

## Features

- **Student management** — Add, edit, delete students
- **Subject management** — Manage courses and class counts
- **Attendance tracking** — Mark present/absent per day (stored in MySQL)
- **Performance marks** — Internal, assignment, and exam scores
- **ML predictions** — Random Forest model using attendance %, internal marks, and assignments
- **Risk assessment** — Low / medium / high risk levels with recommendations
- **PDF reports** — Download per-student prediction reports
- **REST API** — JSON endpoints for integration

## Tech Stack

| Layer | Technology |
|-------|------------|
| Backend | Python, Flask |
| Database | **MySQL 8.0** |
| ORM | SQLAlchemy + PyMySQL |
| ML | scikit-learn (Random Forest) |
| Reports | ReportLab (PDF) |
| Frontend | HTML, CSS, JavaScript (Jinja2 templates) |

## Project Structure

```
smart-attendance-predictor/
├── app/
│   ├── models.py          # SQLAlchemy models (MySQL tables)
│   ├── config.py          # MySQL connection config
│   ├── routes/            # Web + API routes
│   ├── services/          # ML predictor, attendance calculator
│   ├── templates/         # HTML pages
│   └── static/            # CSS, JS
├── database/
│   └── schema.sql         # MySQL schema
├── ml/
│   └── train_model.py     # Train ML model
├── scripts/
│   └── seed_data.py       # Sample data seeder
├── docker-compose.yml     # MySQL container
├── requirements.txt
└── run.py
```

## Quick Start (Windows)

### 1. Install dependencies

```powershell
cd D:\Smart_attendence_predicator
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

### 2. Bootstrap (creates DB + sample data)

```powershell
python scripts\bootstrap.py
```

Uses **MySQL** if `attendance_user` exists; otherwise auto-falls back to **SQLite** (`instance/smart_attendance.db`).

### 3. Run the app

```powershell
python run.py
```

Open **http://127.0.0.1:5000**

---

## MySQL setup (production)

**Option A — Docker:** `docker compose up -d` (requires Docker Desktop)

**Option B — Local MySQL:**

1. Add to `.env`: `MYSQL_ROOT_PASSWORD=your_root_password`
2. Run: `python scripts\setup_mysql.py`
3. Set `USE_SQLITE=false` in `.env`
4. Run: `python scripts\bootstrap.py`

## MySQL Schema

| Table | Purpose |
|-------|---------|
| `students` | Student profiles |
| `subjects` | Course/subject info |
| `attendance_records` | Daily present/absent logs |
| `performance_records` | Internal, assignment, exam marks |
| `predictions` | Cached ML prediction results |

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/students` | List all students |
| GET | `/api/subjects` | List all subjects |
| GET | `/api/attendance/<student_id>/<subject_id>` | Attendance records + summary |
| POST | `/api/predict/<student_id>/<subject_id>` | Run ML prediction |
| GET | `/api/predictions?risk=high` | List predictions (optional risk filter) |
| GET | `/api/performance/<student_id>` | Performance marks |

## ML Model

The predictor uses a **Random Forest Classifier** trained on:

- Attendance percentage
- Internal marks (out of 30)
- Assignment marks (out of 20)

**Outcomes:** `pass`, `at_risk`, `fail`  
**Risk levels:** `low`, `medium`, `high` (75% attendance threshold)

Retrain from the Predictions page or run:

```bash
python ml/train_model.py
```

## Using Local MySQL (without Docker)

1. Install MySQL 8.0 locally
2. Create database and user:

```sql
CREATE DATABASE smart_attendance_db;
CREATE USER 'attendance_user'@'localhost' IDENTIFIED BY 'attendance_pass';
GRANT ALL PRIVILEGES ON smart_attendance_db.* TO 'attendance_user'@'localhost';
FLUSH PRIVILEGES;
```

3. Run `database/schema.sql` manually
4. Update `.env` with your credentials
5. Follow steps 3–5 above

## License

MIT
