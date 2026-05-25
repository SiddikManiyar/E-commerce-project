from flask import Blueprint, jsonify, request

from app.models import AttendanceRecord, Prediction, PerformanceRecord, Student, Subject
from app.services.attendance_calc import calculate_attendance_percentage, get_attendance_summary
from app.services.ml_predictor import predict_student_performance

api_bp = Blueprint("api", __name__)


@api_bp.route("/students", methods=["GET"])
def api_students():
    students = Student.query.all()
    return jsonify([s.to_dict() for s in students])


@api_bp.route("/subjects", methods=["GET"])
def api_subjects():
    subjects = Subject.query.all()
    return jsonify([s.to_dict() for s in subjects])


@api_bp.route("/attendance/<int:student_id>/<int:subject_id>", methods=["GET"])
def api_attendance(student_id, subject_id):
    records = AttendanceRecord.query.filter_by(
        student_id=student_id, subject_id=subject_id
    ).all()
    summary = get_attendance_summary(student_id, subject_id)
    return jsonify({
        "records": [r.to_dict() for r in records],
        "summary": summary,
        "percentage": calculate_attendance_percentage(student_id, subject_id),
    })


@api_bp.route("/predict/<int:student_id>/<int:subject_id>", methods=["POST"])
def api_predict(student_id, subject_id):
    result = predict_student_performance(student_id, subject_id)
    return jsonify(result)


@api_bp.route("/predictions", methods=["GET"])
def api_predictions():
    risk = request.args.get("risk")
    query = Prediction.query
    if risk:
        query = query.filter_by(risk_level=risk)
    return jsonify([p.to_dict() for p in query.all()])


@api_bp.route("/performance/<int:student_id>", methods=["GET"])
def api_performance(student_id):
    records = PerformanceRecord.query.filter_by(student_id=student_id).all()
    return jsonify([r.to_dict() for r in records])
