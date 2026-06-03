"""
WordUp - Aplicación principal
Fase final: registra stats_bp, manejadores de error 404/500,
y arranca StatsWorker.
"""

import os
from flask import Flask, render_template
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()
_stats_worker = None


def create_app():
    app = Flask(
        __name__,
        template_folder="templates",
        static_folder="../static"
    )

    # --- Configuración ---
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    app.config["SQLALCHEMY_DATABASE_URI"] = (
        f"sqlite:///{os.path.join(base_dir, 'wordup.db')}"
    )
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["SECRET_KEY"] = "wordup-dev-key"

    db.init_app(app)

    # --- Registrar blueprints ---
    from app.routes.main  import main_bp
    from app.routes.words import words_bp
    from app.routes.quiz  import quiz_bp
    from app.routes.stats import stats_bp
    app.register_blueprint(main_bp)
    app.register_blueprint(words_bp)
    app.register_blueprint(quiz_bp)
    app.register_blueprint(stats_bp)

    # --- Manejadores de error globales ---
    @app.errorhandler(404)
    def not_found(e):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def server_error(e):
        return render_template("errors/500.html"), 500

    # --- Crear tablas y datos iniciales ---
    with app.app_context():
        from app.persistence import models          # noqa: F401
        db.create_all()
        from app.infrastructure.csv_loader import seed_predefined_libraries
        seed_predefined_libraries(db)

    # --- Arrancar StatsWorker (solo en proceso principal) ---
    global _stats_worker
    if not _is_reloader_process():
        from app.infrastructure.stats_worker import StatsWorker
        _stats_worker = StatsWorker(app, interval=60)
        _stats_worker.start()

    return app


def _is_reloader_process() -> bool:
    return os.environ.get("WERKZEUG_RUN_MAIN") != "true"
