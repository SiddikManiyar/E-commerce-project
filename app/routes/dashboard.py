from flask import Blueprint, render_template

from app.models import AttendanceRecord, Prediction, Student, Subject

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/")
def index():
    stats = {
        "total_students": Student.query.count(),
        "total_subjects": Subject.query.count(),
        "total_attendance_records": AttendanceRecord.query.count(),
        "high_risk_count": Prediction.query.filter_by(risk_level="high").count(),
        "at_risk_predictions": Prediction.query.filter(
            Prediction.predicted_outcome.in_(["at_risk", "fail"])
        ).count(),
    }

    recent_predictions = (
        Prediction.query.order_by(Prediction.predicted_at.desc()).limit(8).all()
    )

    return render_template(
        "dashboard.html",
        stats=stats,
        recent_predictions=recent_predictions,
    )
