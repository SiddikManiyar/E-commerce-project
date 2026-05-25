from datetime import datetime

from app import db


class Student(db.Model):
    __tablename__ = "students"

    id = db.Column(db.Integer, primary_key=True)
    roll_number = db.Column(db.String(50), unique=True, nullable=False)
    full_name = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    department = db.Column(db.String(100), nullable=False)
    semester = db.Column(db.Integer, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    attendance_records = db.relationship("AttendanceRecord", backref="student", lazy=True)
    performance_records = db.relationship("PerformanceRecord", backref="student", lazy=True)
    predictions = db.relationship("Prediction", backref="student", lazy=True)

    def to_dict(self):
        return {
            "id": self.id,
            "roll_number": self.roll_number,
            "full_name": self.full_name,
            "email": self.email,
            "department": self.department,
            "semester": self.semester,
        }


class Subject(db.Model):
    __tablename__ = "subjects"

    id = db.Column(db.Integer, primary_key=True)
    subject_code = db.Column(db.String(20), unique=True, nullable=False)
    subject_name = db.Column(db.String(150), nullable=False)
    total_classes = db.Column(db.Integer, nullable=False, default=40)

    attendance_records = db.relationship("AttendanceRecord", backref="subject", lazy=True)
    performance_records = db.relationship("PerformanceRecord", backref="subject", lazy=True)
    predictions = db.relationship("Prediction", backref="subject", lazy=True)

    def to_dict(self):
        return {
            "id": self.id,
            "subject_code": self.subject_code,
            "subject_name": self.subject_name,
            "total_classes": self.total_classes,
        }


class AttendanceRecord(db.Model):
    __tablename__ = "attendance_records"

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("students.id"), nullable=False)
    subject_id = db.Column(db.Integer, db.ForeignKey("subjects.id"), nullable=False)
    attendance_date = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(10), nullable=False, default="present")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    __table_args__ = (
        db.UniqueConstraint("student_id", "subject_id", "attendance_date", name="unique_attendance"),
    )

    def to_dict(self):
        return {
            "id": self.id,
            "student_id": self.student_id,
            "subject_id": self.subject_id,
            "attendance_date": self.attendance_date.isoformat(),
            "status": self.status,
            "student_name": self.student.full_name if self.student else None,
            "subject_name": self.subject.subject_name if self.subject else None,
        }


class PerformanceRecord(db.Model):
    __tablename__ = "performance_records"

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("students.id"), nullable=False)
    subject_id = db.Column(db.Integer, db.ForeignKey("subjects.id"), nullable=False)
    internal_marks = db.Column(db.Numeric(5, 2), nullable=False, default=0)
    assignment_marks = db.Column(db.Numeric(5, 2), nullable=False, default=0)
    exam_marks = db.Column(db.Numeric(5, 2), nullable=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    __table_args__ = (
        db.UniqueConstraint("student_id", "subject_id", name="unique_performance"),
    )

    def to_dict(self):
        return {
            "id": self.id,
            "student_id": self.student_id,
            "subject_id": self.subject_id,
            "internal_marks": float(self.internal_marks),
            "assignment_marks": float(self.assignment_marks),
            "exam_marks": float(self.exam_marks) if self.exam_marks else None,
            "student_name": self.student.full_name if self.student else None,
            "subject_name": self.subject.subject_name if self.subject else None,
        }


class Prediction(db.Model):
    __tablename__ = "predictions"

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("students.id"), nullable=False)
    subject_id = db.Column(db.Integer, db.ForeignKey("subjects.id"), nullable=False)
    attendance_percentage = db.Column(db.Numeric(5, 2), nullable=False)
    risk_level = db.Column(db.String(10), nullable=False)
    predicted_outcome = db.Column(db.String(10), nullable=False)
    confidence = db.Column(db.Numeric(5, 2), nullable=False)
    recommendation = db.Column(db.Text, nullable=True)
    predicted_at = db.Column(db.DateTime, default=datetime.utcnow)

    __table_args__ = (
        db.UniqueConstraint("student_id", "subject_id", name="unique_prediction"),
    )

    def to_dict(self):
        return {
            "id": self.id,
            "student_id": self.student_id,
            "subject_id": self.subject_id,
            "attendance_percentage": float(self.attendance_percentage),
            "risk_level": self.risk_level,
            "predicted_outcome": self.predicted_outcome,
            "confidence": float(self.confidence),
            "recommendation": self.recommendation,
            "predicted_at": self.predicted_at.isoformat() if self.predicted_at else None,
            "student_name": self.student.full_name if self.student else None,
            "roll_number": self.student.roll_number if self.student else None,
            "subject_name": self.subject.subject_name if self.subject else None,
        }
