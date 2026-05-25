# Smart Attendance Predictor — Folder Structure

```
D:\Smart_attendence_predicator\
│
├── 📁 app\                          # Main Flask application
│   ├── __init__.py                  # App factory, blueprints, DB init
│   ├── config.py                    # MySQL/SQLite config (port 3307)
│   ├── models.py                    # DB models (Student, Subject, etc.)
│   │
│   ├── 📁 routes\                   # URL routes / controllers
│   │   ├── __init__.py
│   │   ├── api.py                   # REST API endpoints
│   │   ├── attendance.py            # Attendance & performance marks
│   │   ├── dashboard.py             # Home dashboard
│   │   ├── predictions.py           # ML predictions & PDF reports
│   │   └── students.py              # Students & subjects CRUD
│   │
│   ├── 📁 services\                 # Business logic
│   │   ├── __init__.py
│   │   ├── attendance_calc.py       # Attendance % calculator
│   │   └── ml_predictor.py          # ML model train & predict
│   │
│   ├── 📁 static\                    # CSS & JavaScript
│   │   ├── 📁 css\
│   │   │   └── style.css
│   │   └── 📁 js\
│   │       └── app.js
│   │
│   └── 📁 templates\                # HTML pages (Jinja2)
│       ├── base.html                # Layout (sidebar, nav)
│       ├── dashboard.html           # Home page
│       ├── 📁 attendance\
│       │   ├── index.html             # Mark attendance
│       │   ├── performance.html       # Enter marks
│       │   └── summary.html           # Attendance summary
│       ├── 📁 errors\
│       │   └── database.html          # DB connection error page
│       ├── 📁 predictions\
│       │   └── index.html             # ML predictions
│       └── 📁 students\
│           ├── form.html              # Add/Edit student
│           ├── list.html              # Student list
│           ├── subjects.html          # Subject list
│           └── subject_form.html      # Add subject
│
├── 📁 database\                     # MySQL SQL scripts
│   ├── schema.sql                   # Full table schema
│   └── setup_user.sql               # Create DB & user
│
├── 📁 instance\                     # SQLite fallback DB (dev only)
│   └── smart_attendance.db
│
├── 📁 ml\                           # Machine learning
│   ├── train_model.py               # Train model script
│   └── model.joblib                 # Saved Random Forest model
│
├── 📁 scripts\                      # Setup & utility scripts
│   ├── bootstrap.py                 # One-shot: tables + seed data
│   ├── init_db.py                   # Create database tables
│   ├── seed_data.py                 # Insert sample students/data
│   └── setup_mysql.py               # Create MySQL user & database
│
├── 📁 venv\                         # Python virtual environment
│
├── .env                             # Your secrets (port 3307, password)
├── .env.example                     # Config template
├── .gitignore
├── docker-compose.yml               # MySQL Docker (optional)
├── FOLDER_STRUCTURE.md              # This file
├── README.md                        # Project documentation
├── requirements.txt                 # Python dependencies
└── run.py                           # ▶ START THE APP
```

---

## What each part does

| Folder / File | Purpose |
|---------------|---------|
| `app/` | Flask backend — routes, models, ML, UI templates |
| `app/routes/` | Handles HTTP requests (pages + API) |
| `app/services/` | Attendance math + ML prediction logic |
| `app/templates/` | HTML pages shown in the browser |
| `app/static/` | CSS styling and JavaScript |
| `database/` | SQL files for MySQL setup |
| `ml/` | Trained machine learning model |
| `scripts/` | One-time setup commands |
| `instance/` | Local SQLite DB (only if MySQL unavailable) |
| `run.py` | Command to start the web server |

---

## Run command

```powershell
cd D:\Smart_attendence_predicator; .\venv\Scripts\activate; python run.py
```

Open: **http://127.0.0.1:5000**
