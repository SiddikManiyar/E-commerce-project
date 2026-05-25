from io import BytesIO

from flask import Blueprint, flash, redirect, render_template, request, send_file, url_for
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from app.models import Prediction, Student, Subject
from app.services.ml_predictor import predict_all_students, predict_student_performance, train_and_save_model

predictions_bp = Blueprint("predictions", __name__)


@predictions_bp.route("/")
def index():
    predictions = Prediction.query.order_by(Prediction.predicted_at.desc()).all()
    students = Student.query.order_by(Student.full_name).all()
    subjects = Subject.query.order_by(Subject.subject_name).all()
    return render_template(
        "predictions/index.html",
        predictions=predictions,
        students=students,
        subjects=subjects,
    )


@predictions_bp.route("/run", methods=["POST"])
def run_prediction():
    student_id = request.form.get("student_id")
    subject_id = request.form.get("subject_id")

    if student_id and subject_id:
        result = predict_student_performance(int(student_id), int(subject_id))
        flash(
            f"Prediction: {result['predicted_outcome'].upper()} "
            f"({result['confidence']}% confidence)",
            "success",
        )
    elif student_id:
        count = 0
        for subject in Subject.query.all():
            predict_student_performance(int(student_id), subject.id)
            count += 1
        flash(f"Generated {count} predictions for selected student.", "success")
    else:
        results = predict_all_students()
        flash(f"Generated {len(results)} predictions.", "success")

    return redirect(url_for("predictions.index"))


@predictions_bp.route("/train", methods=["POST"])
def train_model():
    _, accuracy = train_and_save_model()
    flash(f"ML model retrained. Test accuracy: {accuracy:.2%}", "success")
    return redirect(url_for("predictions.index"))


@predictions_bp.route("/report/<int:student_id>")
def download_report(student_id):
    student = Student.query.get_or_404(student_id)
    predictions = Prediction.query.filter_by(student_id=student_id).all()

    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []

    story.append(Paragraph("Smart Attendance Predictor - Student Report", styles["Title"]))
    story.append(Spacer(1, 12))
    story.append(Paragraph(f"Name: {student.full_name}", styles["Normal"]))
    story.append(Paragraph(f"Roll No: {student.roll_number}", styles["Normal"]))
    story.append(Paragraph(f"Department: {student.department} | Semester: {student.semester}", styles["Normal"]))
    story.append(Spacer(1, 20))

    if predictions:
        data = [["Subject", "Attendance %", "Outcome", "Risk", "Confidence"]]
        for p in predictions:
            data.append([
                p.subject.subject_name,
                f"{float(p.attendance_percentage):.1f}%",
                p.predicted_outcome.upper(),
                p.risk_level.upper(),
                f"{float(p.confidence):.1f}%",
            ])

        table = Table(data, colWidths=[140, 80, 80, 60, 80])
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#4f46e5")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
        ]))
        story.append(table)

        story.append(Spacer(1, 20))
        story.append(Paragraph("Recommendations:", styles["Heading3"]))
        for p in predictions:
            story.append(Paragraph(
                f"<b>{p.subject.subject_name}:</b> {p.recommendation or 'N/A'}",
                styles["Normal"],
            ))
    else:
        story.append(Paragraph("No predictions available. Run predictions first.", styles["Normal"]))

    doc.build(story)
    buffer.seek(0)

    return send_file(
        buffer,
        as_attachment=True,
        download_name=f"report_{student.roll_number}.pdf",
        mimetype="application/pdf",
    )
