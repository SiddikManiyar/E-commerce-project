from app.models import AttendanceRecord, Subject


def calculate_attendance_percentage(student_id: int, subject_id: int) -> float:
    records = AttendanceRecord.query.filter_by(
        student_id=student_id, subject_id=subject_id
    ).all()

    if not records:
        return 0.0

    present = sum(1 for r in records if r.status == "present")
    return round((present / len(records)) * 100, 2)


def get_attendance_summary(student_id: int, subject_id: int) -> dict:
    records = AttendanceRecord.query.filter_by(
        student_id=student_id, subject_id=subject_id
    ).all()
    subject = Subject.query.get(subject_id)

    present = sum(1 for r in records if r.status == "present")
    absent = sum(1 for r in records if r.status == "absent")
    total = len(records)
    percentage = round((present / total) * 100, 2) if total > 0 else 0.0

    required = 75.0
    classes_needed = 0
    if subject and percentage < required and total > 0:
        target_present = int((required / 100) * (total + 10))
        classes_needed = max(0, target_present - present)

    return {
        "total_classes": total,
        "present": present,
        "absent": absent,
        "percentage": percentage,
        "required_percentage": required,
        "classes_needed_for_75": classes_needed,
        "subject_total_classes": subject.total_classes if subject else 40,
    }
