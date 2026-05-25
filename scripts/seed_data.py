"""Seed the MySQL database with sample students, subjects, attendance, and marks."""
import random
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import create_app, db
from app.models import AttendanceRecord, PerformanceRecord, Student, Subject
from app.services.ml_predictor import predict_all_students, train_and_save_model

SAMPLE_STUDENTS = [
    ("CS2021001", "Aditya Sharma", "aditya@college.edu", "Computer Science", 5),
    ("CS2021002", "Priya Patel", "priya@college.edu", "Computer Science", 5),
    ("CS2021003", "Rahul Verma", "rahul@college.edu", "Computer Science", 5),
    ("CS2021004", "Sneha Reddy", "sneha@college.edu", "Computer Science", 5),
    ("CS2021005", "Amit Kumar", "amit@college.edu", "Information Technology", 5),
]

SAMPLE_SUBJECTS = [
    ("CS501", "Machine Learning", 40),
    ("CS502", "Database Management Systems", 40),
    ("CS503", "Computer Networks", 35),
]


def seed():
    app = create_app()
    with app.app_context():
        db.create_all()
        if Student.query.count() > 0:
            print("Database already has data. Skipping seed.")
            return

        print("Seeding students...")
        students = []
        for roll, name, email, dept, sem in SAMPLE_STUDENTS:
            s = Student(roll_number=roll, full_name=name, email=email, department=dept, semester=sem)
            db.session.add(s)
            students.append(s)

        print("Seeding subjects...")
        subjects = []
        for code, name, total in SAMPLE_SUBJECTS:
            sub = Subject(subject_code=code, subject_name=name, total_classes=total)
            db.session.add(sub)
            subjects.append(sub)

        db.session.commit()

        print("Seeding attendance records...")
        base_date = date.today() - timedelta(days=30)
        for student in students:
            for subject in subjects:
                attendance_rate = random.uniform(0.55, 0.98)
                for day in range(20):
                    d = base_date + timedelta(days=day)
                    if d.weekday() >= 6:
                        continue
                    status = "present" if random.random() < attendance_rate else "absent"
                    db.session.add(
                        AttendanceRecord(
                            student_id=student.id,
                            subject_id=subject.id,
                            attendance_date=d,
                            status=status,
                        )
                    )

        print("Seeding performance marks...")
        for student in students:
            for subject in subjects:
                db.session.add(
                    PerformanceRecord(
                        student_id=student.id,
                        subject_id=subject.id,
                        internal_marks=round(random.uniform(8, 28), 1),
                        assignment_marks=round(random.uniform(5, 19), 1),
                        exam_marks=round(random.uniform(35, 95), 1) if random.random() > 0.3 else None,
                    )
                )

        db.session.commit()

        print("Training ML model...")
        train_and_save_model()

        print("Running predictions...")
        results = predict_all_students()
        print(f"Seeded {len(students)} students, {len(subjects)} subjects, {len(results)} predictions.")
        print("Done! Run: python run.py")


if __name__ == "__main__":
    seed()
