"""
WordUp - Rutas principales
Capa de interfaz: inicio, detalle de biblioteca y exportación.

Fase 7: agrega GET /export que descarga el progreso del usuario
como archivo JSON usando ConfigManager.export_progress().
"""

import json
import io
from flask import (Blueprint, render_template, redirect,
                   url_for, flash, send_file)
from app.persistence.models import Library, Word, QuizSession
from app.business_logic.flashcard_service import FlashcardService

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    """
    Ruta raíz. Carga las 4 bibliotecas con sus estadísticas.
    """
    libraries = Library.query.all()

    libraries_data = []
    for lib in libraries:
        stats = FlashcardService.get_library_stats(lib.id)
        libraries_data.append({
            "id":          lib.id,
            "nombre":      lib.nombre,
            "tipo":        lib.tipo,
            "descripcion": lib.descripcion,
            "total":       stats.get("total", 0),
            "dominadas":   stats.get("dominadas", 0),
            "dominio":     stats.get("dominio", 0.0),
        })

    return render_template("index.html", libraries=libraries_data)


@main_bp.route("/library/<int:library_id>")
def library_detail(library_id):
    """
    GET /library/<library_id>
    Muestra el detalle completo de una biblioteca.
    """
    library = Library.query.get(library_id)
    if not library:
        flash("Biblioteca no encontrada.", "error")
        return redirect(url_for("main.index"))

    words = (
        Word.query
        .filter_by(library_id=library_id)
        .order_by(Word.porcentaje_dominio.asc())
        .all()
    )

    sessions = (
        QuizSession.query
        .filter_by(library_id=library_id)
        .order_by(QuizSession.fecha.desc())
        .limit(10)
        .all()
    )

    stats = FlashcardService.get_library_stats(library_id)

    categorias = {}
    for w in words:
        cat = w.categoria or "Sin categoría"
        categorias.setdefault(cat, 0)
        categorias[cat] += 1

    return render_template(
        "library.html",
        library=library,
        words=words,
        sessions=sessions,
        stats=stats,
        categorias=categorias,
    )


@main_bp.route("/export")
def export_progress():
    """
    GET /export
    Genera y descarga el progreso completo del usuario como JSON.

    Usa ConfigManager.export_progress() que combina config.json
    y stats.json en un único objeto descargable.

    send_file con as_attachment=True fuerza la descarga en lugar
    de mostrar el JSON en el navegador.
    """
    from app.infrastructure.config_manager import ConfigManager

    # Construir el JSON de exportación enriquecido con datos de BD
    libraries = Library.query.all()
    export_data = ConfigManager.export_progress()

    # Enriquecer con datos actuales de la BD por biblioteca
    libraries_detail = {}
    for lib in libraries:
        stats  = FlashcardService.get_library_stats(lib.id)
        words  = Word.query.filter_by(library_id=lib.id).all()
        sessions = (
            QuizSession.query
            .filter_by(library_id=lib.id)
            .order_by(QuizSession.fecha.desc())
            .all()
        )
        libraries_detail[lib.nombre] = {
            "tipo":       lib.tipo,
            "stats":      stats,
            "sesiones":   [s.to_dict() for s in sessions],
            "palabras":   [w.to_dict() for w in words],
        }

    export_data["libraries_detail"] = libraries_detail

    # Serializar a bytes para send_file
    json_bytes = io.BytesIO(
        json.dumps(export_data, ensure_ascii=False, indent=2).encode("utf-8")
    )
    json_bytes.seek(0)

    return send_file(
        json_bytes,
        mimetype="application/json",
        as_attachment=True,
        download_name="wordup_progress.json",
    )
