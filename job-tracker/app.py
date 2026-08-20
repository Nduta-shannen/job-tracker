from flask import Flask
from flask_migrate import Migrate

from config import Config
from extensions import db, login_manager
from models import User


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    login_manager.init_app(app)
    Migrate(app, db)

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    from routes.main import bp as main_bp
    from routes.auth import bp as auth_bp
    from routes.employer import bp as employer_bp
    from routes.applications import bp as applications_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(employer_bp)
    app.register_blueprint(applications_bp)

    @app.context_processor
    def inject_job_types():
        return {"JOB_TYPES": ["full-time", "part-time", "contract", "internship"]}

    with app.app_context():
        db.create_all()

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True, port=5000)
