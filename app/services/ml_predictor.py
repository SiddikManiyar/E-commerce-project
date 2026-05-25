import os
from pathlib import Path

import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split

from app import db
from app.models import AttendanceRecord, PerformanceRecord, Prediction, Student, Subject
from app.services.attendance_calc import calculate_attendance_percentage

MODEL_PATH = Path(__file__).resolve().parent.parent.parent / "ml" / "model.joblib"


def _generate_training_data():
    """Synthetic training data based on academic rules."""
    np.random.seed(42)
    samples = []
    labels = []

    for _ in range(500):
        attendance = np.random.uniform(40, 100)
        internal = np.random.uniform(0, 30)
        assignment = np.random.uniform(0, 20)

        score = (attendance * 0.4) + (internal * 1.5) + (assignment * 1.2)
        label = 1 if score >= 65 and attendance >= 75 else 0

        samples.append([attendance, internal, assignment])
        labels.append(label)

    return np.array(samples), np.array(labels)


def train_and_save_model():
    X, y = _generate_training_data()
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)

    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, MODEL_PATH)
    return model, model.score(X_test, y_test)


def load_model():
    if MODEL_PATH.exists():
        return joblib.load(MODEL_PATH)
    model, _ = train_and_save_model()
    return model


def _get_risk_level(attendance_pct: float, outcome: str) -> str:
    if outcome == "fail" or attendance_pct < 60:
        return "high"
    if outcome == "at_risk" or attendance_pct < 75:
        return "medium"
    return "low"


def _get_recommendation(attendance_pct: float, internal: float, assignment: float, outcome: str) -> str:
    tips = []
    if attendance_pct < 75:
        needed = max(0, int((75 - attendance_pct) / 2))
        tips.append(f"Attend at least {needed} more classes to reach 75% attendance.")
    if internal < 15:
        tips.append("Focus on improving internal assessment scores.")
    if assignment < 10:
        tips.append("Submit pending assignments to boost assignment marks.")
    if outcome == "pass":
        tips.append("Keep up the good work — maintain current performance.")
    elif outcome == "at_risk":
        tips.append("You are at risk — prioritize attendance and upcoming internals.")
    else:
        tips.append("Immediate intervention recommended — meet your academic advisor.")

    return " ".join(tips)


def predict_student_performance(student_id: int, subject_id: int) -> dict:
    model = load_model()

    attendance_pct = calculate_attendance_percentage(student_id, subject_id)
    perf = PerformanceRecord.query.filter_by(
        student_id=student_id, subject_id=subject_id
    ).first()

    internal = float(perf.internal_marks) if perf else 0.0
    assignment = float(perf.assignment_marks) if perf else 0.0

    features = np.array([[attendance_pct, internal, assignment]])
    proba = model.predict_proba(features)[0]
    prediction = int(model.predict(features)[0])

    confidence = round(max(proba) * 100, 2)

    if prediction == 1 and attendance_pct >= 75:
        outcome = "pass"
    elif prediction == 0 and attendance_pct < 60:
        outcome = "fail"
    else:
        outcome = "at_risk"

    risk = _get_risk_level(attendance_pct, outcome)
    recommendation = _get_recommendation(attendance_pct, internal, assignment, outcome)

    result = {
        "student_id": student_id,
        "subject_id": subject_id,
        "attendance_percentage": attendance_pct,
        "internal_marks": internal,
        "assignment_marks": assignment,
        "predicted_outcome": outcome,
        "risk_level": risk,
        "confidence": confidence,
        "recommendation": recommendation,
    }

    _save_prediction(result)
    return result


def _save_prediction(result: dict):
    existing = Prediction.query.filter_by(
        student_id=result["student_id"],
        subject_id=result["subject_id"],
    ).first()

    if existing:
        existing.attendance_percentage = result["attendance_percentage"]
        existing.risk_level = result["risk_level"]
        existing.predicted_outcome = result["predicted_outcome"]
        existing.confidence = result["confidence"]
        existing.recommendation = result["recommendation"]
    else:
        db.session.add(
            Prediction(
                student_id=result["student_id"],
                subject_id=result["subject_id"],
                attendance_percentage=result["attendance_percentage"],
                risk_level=result["risk_level"],
                predicted_outcome=result["predicted_outcome"],
                confidence=result["confidence"],
                recommendation=result["recommendation"],
            )
        )
    db.session.commit()


def predict_all_students():
    results = []
    students = Student.query.all()
    subjects = Subject.query.all()

    for student in students:
        for subject in subjects:
            has_data = (
                AttendanceRecord.query.filter_by(
                    student_id=student.id, subject_id=subject.id
                ).count()
                > 0
                or PerformanceRecord.query.filter_by(
                    student_id=student.id, subject_id=subject.id
                ).first()
            )
            if has_data:
                result = predict_student_performance(student.id, subject.id)
                result["student_name"] = student.full_name
                result["roll_number"] = student.roll_number
                result["subject_name"] = subject.subject_name
                results.append(result)

    return results
