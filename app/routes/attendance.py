from datetime import datetime

from flask import Blueprint, flash, redirect, render_template, request, url_for

from app import db
from app.models import AttendanceRecord, PerformanceRecord, Student, Subject
from app.services.attendance_calc import get_attendance_summary

attendance_bp = Blueprint("attendance", __name__)


@attendance_bp.route("/")
def index():
    records = (
        AttendanceRecord.query.order_by(AttendanceRecord.attendance_date.desc())
        .limit(50)
        .all()
    )
    students = Student.query.order_by(Student.full_name).all()
    subjects = Subject.query.order_by(Subject.subject_name).all()
    return render_template(
        "attendance/index.html",
        records=records,
        students=students,
        subjects=subjects,
    )


@attendance_bp.route("/mark", methods=["POST"])
def mark_attendance():
    student_id = int(request.form["student_id"])
    subject_id = int(request.form["subject_id"])
    attendance_date = datetime.strptime(request.form["attendance_date"], "%Y-%m-%d").date()
    status = request.form.get("status", "present")
    if status not in ("present", "absent"):
        flash("Invalid attendance status.", "error")
        return redirect(url_for("attendance.index"))

    existing = AttendanceRecord.query.filter_by(
        student_id=student_id,
        subject_id=subject_id,
        attendance_date=attendance_date,
    ).first()

    if existing:
        existing.status = status
        flash("Attendance updated for this date.", "info")
    else:
        db.session.add(
            AttendanceRecord(
                student_id=student_id,
                subject_id=subject_id,
                attendance_date=attendance_date,
                status=status,
            )
        )
        flash("Attendance marked successfully.", "success")

    db.session.commit()
    return redirect(url_for("attendance.index"))


@attendance_bp.route("/performance", methods=["GET", "POST"])
def performance():
    students = Student.query.order_by(Student.full_name).all()
    subjects = Subject.query.order_by(Subject.subject_name).all()

    if request.method == "POST":
        student_id = int(request.form["student_id"])
        subject_id = int(request.form["subject_id"])

        perf = PerformanceRecord.query.filter_by(
            student_id=student_id, subject_id=subject_id
        ).first()

        if not perf:
            perf = PerformanceRecord(student_id=student_id, subject_id=subject_id)
            db.session.add(perf)

        perf.internal_marks = float(request.form["internal_marks"])
        perf.assignment_marks = float(request.form["assignment_marks"])
        exam = request.form.get("exam_marks")
        perf.exam_marks = float(exam) if exam else None
        db.session.commit()
        flash("Performance marks saved.", "success")
        return redirect(url_for("attendance.performance"))

    performances = PerformanceRecord.query.all()
    return render_template(
        "attendance/performance.html",
        students=students,
        subjects=subjects,
        performances=performances,
    )


@attendance_bp.route("/summary/<int:student_id>/<int:subject_id>")
def summary(student_id, subject_id):
    student = Student.query.get_or_404(student_id)
    subject = Subject.query.get_or_404(subject_id)
    summary_data = get_attendance_summary(student_id, subject_id)
    return render_template(
        "attendance/summary.html",
        student=student,
        subject=subject,
        summary=summary_data,
    )
