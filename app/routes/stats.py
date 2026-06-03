"""
WordUp - Rutas de estadísticas
Capa de interfaz: panel global de progreso del usuario.

Consolida datos de todas las bibliotecas en una sola vista:
dominio por biblioteca, historial de sesiones recientes,
palabras más falladas y tendencia de progreso.
"""

from flask import Blueprint, render_template
from app.persistence.models import Library, Word, QuizSession
from app.business_logic.flashcard_service import FlashcardService

stats_bp = Blueprint("stats", __name__, url_prefix="/stats")


@stats_bp.route("/")
def overview():
    """
    GET /stats/
    Panel de estadísticas globales del usuario.
    Consolida datos de las 4 bibliotecas en una sola vista.
    """
    libraries = Library.query.all()

    # Estadísticas por biblioteca
    libs_stats = []
    total_palabras_global   = 0
    total_dominadas_global  = 0
    total_sesiones_global   = 0

    for lib in libraries:
        stats    = FlashcardService.get_library_stats(lib.id)
        sesiones = QuizSession.query.filter_by(library_id=lib.id).count()

        total_palabras_global  += stats.get("total", 0)
        total_dominadas_global += stats.get("dominadas", 0)
        total_sesiones_global  += sesiones

        libs_stats.append({
            "id":        lib.id,
            "nombre":    lib.nombre,
            "tipo":      lib.tipo,
            "total":     stats.get("total", 0),
            "dominadas": stats.get("dominadas", 0),
            "dominio":   stats.get("dominio", 0.0),
            "sesiones":  sesiones,
        })

    # Dominio global ponderado
    if total_palabras_global > 0:
        dominio_global = round(
            sum(
                s["dominio"] * s["total"]
                for s in libs_stats
                if s["total"] > 0
            ) / total_palabras_global, 1
        )
    else:
        dominio_global = 0.0

    # Últimas 15 sesiones globales (todas las bibliotecas)
    sesiones_recientes = (
        QuizSession.query
        .order_by(QuizSession.fecha.desc())
        .limit(15)
        .all()
    )

    # Enriquecer sesiones con nombre de biblioteca
    sesiones_data = []
    lib_map = {lib.id: lib.nombre for lib in libraries}
    for s in sesiones_recientes:
        sesiones_data.append({
            "fecha":       s.fecha.strftime("%d/%m/%Y %H:%M"),
            "biblioteca":  lib_map.get(s.library_id, "—"),
            "total":       s.total_cards,
            "correctas":   s.correctas,
            "incorrectas": s.incorrectas,
            "porcentaje":  s.porcentaje(),
        })

    # Top 10 palabras más falladas (con al menos 1 intento)
    palabras_falladas = (
        Word.query
        .filter(Word.veces_incorrecta > 0)
        .order_by(Word.porcentaje_dominio.asc())
        .limit(10)
        .all()
    )

    # Top 10 palabras más dominadas
    palabras_dominadas = (
        Word.query
        .filter(Word.porcentaje_dominio >= 80)
        .order_by(Word.porcentaje_dominio.desc())
        .limit(10)
        .all()
    )

    return render_template(
        "stats/stats.html",
        libs_stats=libs_stats,
        dominio_global=dominio_global,
        total_palabras=total_palabras_global,
        total_dominadas=total_dominadas_global,
        total_sesiones=total_sesiones_global,
        sesiones_recientes=sesiones_data,
        palabras_falladas=palabras_falladas,
        palabras_dominadas=palabras_dominadas,
    )
