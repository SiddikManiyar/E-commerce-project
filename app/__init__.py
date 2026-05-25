from flask import Flask, render_template
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.exc import OperationalError

from app.config import Config

db = SQLAlchemy()


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    app.config["DATABASE_BACKEND"] = config_class.DATABASE_BACKEND

    db.init_app(app)

    from app.routes.dashboard import dashboard_bp
    from app.routes.students import students_bp
    from app.routes.attendance import attendance_bp
    from app.routes.predictions import predictions_bp
    from app.routes.api import api_bp

    app.register_blueprint(dashboard_bp)
    app.register_blueprint(students_bp, url_prefix="/students")
    app.register_blueprint(attendance_bp, url_prefix="/attendance")
    app.register_blueprint(predictions_bp, url_prefix="/predictions")
    app.register_blueprint(api_bp, url_prefix="/api")

    @app.errorhandler(OperationalError)
    def handle_db_error(error):
        return render_template(
            "errors/database.html",
            error=str(error.orig) if getattr(error, "orig", None) else str(error),
            backend=app.config.get("DATABASE_BACKEND", "unknown"),
        ), 500

    @app.cli.command("init-db")
    def init_db():
        db.create_all()
        print(f"Tables created ({app.config.get('DATABASE_BACKEND')}).")

    with app.app_context():
        db.create_all()

    return app
