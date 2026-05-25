from flask import Blueprint, flash, redirect, render_template, request, url_for
from sqlalchemy.exc import IntegrityError

from app import db
from app.models import Student, Subject

students_bp = Blueprint("students", __name__)


@students_bp.route("/")
def list_students():
    students = Student.query.order_by(Student.full_name).all()
    return render_template("students/list.html", students=students)


@students_bp.route("/add", methods=["GET", "POST"])
def add_student():
    if request.method == "POST":
        student = Student(
            roll_number=request.form["roll_number"].strip(),
            full_name=request.form["full_name"].strip(),
            email=request.form["email"].strip(),
            department=request.form["department"].strip(),
            semester=int(request.form["semester"]),
        )
        try:
            db.session.add(student)
            db.session.commit()
            flash("Student added successfully.", "success")
            return redirect(url_for("students.list_students"))
        except IntegrityError:
            db.session.rollback()
            flash("Roll number or email already exists.", "error")

    return render_template("students/form.html", student=None)


@students_bp.route("/<int:student_id>/edit", methods=["GET", "POST"])
def edit_student(student_id):
    student = Student.query.get_or_404(student_id)

    if request.method == "POST":
        student.roll_number = request.form["roll_number"].strip()
        student.full_name = request.form["full_name"].strip()
        student.email = request.form["email"].strip()
        student.department = request.form["department"].strip()
        student.semester = int(request.form["semester"])
        db.session.commit()
        flash("Student updated successfully.", "success")
        return redirect(url_for("students.list_students"))

    return render_template("students/form.html", student=student)


@students_bp.route("/<int:student_id>/delete", methods=["POST"])
def delete_student(student_id):
    student = Student.query.get_or_404(student_id)
    db.session.delete(student)
    db.session.commit()
    flash("Student deleted.", "info")
    return redirect(url_for("students.list_students"))


@students_bp.route("/subjects")
def list_subjects():
    subjects = Subject.query.order_by(Subject.subject_name).all()
    return render_template("students/subjects.html", subjects=subjects)


@students_bp.route("/subjects/add", methods=["GET", "POST"])
def add_subject():
    if request.method == "POST":
        subject = Subject(
            subject_code=request.form["subject_code"].strip(),
            subject_name=request.form["subject_name"].strip(),
            total_classes=int(request.form["total_classes"]),
        )
        db.session.add(subject)
        db.session.commit()
        flash("Subject added successfully.", "success")
        return redirect(url_for("students.list_subjects"))

    return render_template("students/subject_form.html", subject=None)
