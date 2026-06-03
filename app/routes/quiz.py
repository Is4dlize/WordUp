"""
WordUp - Rutas del quiz
Capa de interfaz: gestiona el flujo del quiz de flashcards.

Fase 5: al iniciar un quiz se guarda la biblioteca activa
en config.json mediante ConfigManager.
"""

from flask import (Blueprint, render_template, request,
                   redirect, url_for, flash, session)
from app.business_logic.strategies import get_strategy_for_library
from app.business_logic.flashcard_service import FlashcardService
from app.persistence.models import Library

quiz_bp = Blueprint("quiz", __name__, url_prefix="/quiz")


# ----------------------------------------------------------
# Iniciar quiz
# ----------------------------------------------------------

@quiz_bp.route("/start/<int:library_id>")
def start(library_id):
    """
    GET /quiz/start/<library_id>
    Inicia una nueva sesión de quiz para la biblioteca indicada.
    """
    strategy = get_strategy_for_library(library_id)
    if not strategy:
        flash("Biblioteca no encontrada.", "error")
        return redirect(url_for("main.index"))

    service = FlashcardService(strategy)
    started = service.start_session(limit=20)

    if not started:
        flash("Esta biblioteca no tiene palabras todavía. "
              "Agrega algunas antes de practicar.", "error")
        return redirect(url_for("main.index"))

    # Guardar estado de la sesión en la cookie Flask
    session["quiz_library_id"]  = library_id
    session["quiz_word_ids"]    = [w.id for w in service._words]
    session["quiz_index"]       = 0
    session["quiz_correctas"]   = 0
    session["quiz_incorrectas"] = 0

    # Fase 5: guardar última biblioteca usada en config.json
    from app.infrastructure.config_manager import ConfigManager
    ConfigManager.set_last_library(library_id)

    return redirect(url_for("quiz.show_card"))


# ----------------------------------------------------------
# Mostrar tarjeta actual
# ----------------------------------------------------------

@quiz_bp.route("/card")
def show_card():
    """
    GET /quiz/card
    Muestra la tarjeta actual del quiz.
    """
    if "quiz_word_ids" not in session:
        flash("No hay una sesión de quiz activa.", "error")
        return redirect(url_for("main.index"))

    word_ids = session["quiz_word_ids"]
    index    = session["quiz_index"]

    if index >= len(word_ids):
        return redirect(url_for("quiz.summary"))

    from app.persistence.word_repository import WordRepository
    word = WordRepository.get_by_id(word_ids[index])
    if not word:
        flash("Error al cargar la tarjeta.", "error")
        return redirect(url_for("main.index"))

    library = Library.query.get(session["quiz_library_id"])

    card = {
        "word_id":   word.id,
        "english":   word.english,
        "spanish":   word.spanish,
        "categoria": word.categoria,
        "dominio":   word.porcentaje_dominio,
        "card_num":  index + 1,
        "total":     len(word_ids),
    }

    return render_template(
        "quiz/quiz.html",
        card=card,
        library=library,
        correctas=session["quiz_correctas"],
        incorrectas=session["quiz_incorrectas"],
    )


# ----------------------------------------------------------
# Registrar respuesta
# ----------------------------------------------------------

@quiz_bp.route("/answer", methods=["POST"])
def answer():
    """
    POST /quiz/answer
    Registra si el usuario sabía la palabra y avanza al siguiente.
    """
    if "quiz_word_ids" not in session:
        return redirect(url_for("main.index"))

    word_id = int(request.form.get("word_id", 0))
    correct = request.form.get("correct") == "1"

    from app.persistence.word_repository import WordRepository
    from app import db
    word = WordRepository.get_by_id(word_id)
    if word:
        word.registrar_respuesta(correct)
        db.session.commit()

    if correct:
        session["quiz_correctas"] = session.get("quiz_correctas", 0) + 1
    else:
        session["quiz_incorrectas"] = session.get("quiz_incorrectas", 0) + 1

    session["quiz_index"] = session.get("quiz_index", 0) + 1
    session.modified = True

    return redirect(url_for("quiz.show_card"))


# ----------------------------------------------------------
# Resumen de sesión
# ----------------------------------------------------------

@quiz_bp.route("/summary")
def summary():
    """
    GET /quiz/summary
    Muestra el resumen al finalizar el quiz y guarda la sesión en BD.
    """
    if "quiz_word_ids" not in session:
        return redirect(url_for("main.index"))

    library_id  = session.get("quiz_library_id")
    correctas   = session.get("quiz_correctas", 0)
    incorrectas = session.get("quiz_incorrectas", 0)
    total       = correctas + incorrectas
    porcentaje  = round((correctas / total * 100) if total > 0 else 0, 1)

    library = Library.query.get(library_id)

    # Guardar sesión en la BD
    from app.persistence.models import QuizSession
    from app import db
    quiz_session = QuizSession(
        library_id  = library_id,
        total_cards = total,
        correctas   = correctas,
        incorrectas = incorrectas,
    )
    db.session.add(quiz_session)
    db.session.commit()

    # Estadísticas actualizadas desde BD
    stats = FlashcardService.get_library_stats(library_id)

    summary_data = {
        "library_nombre": library.nombre if library else "—",
        "library_id":     library_id,
        "total":          total,
        "correctas":      correctas,
        "incorrectas":    incorrectas,
        "porcentaje":     porcentaje,
        "dominadas":      stats.get("dominadas", 0),
        "dominio":        stats.get("dominio", 0.0),
    }

    # Limpiar sesión de quiz
    for key in ["quiz_library_id", "quiz_word_ids", "quiz_index",
                "quiz_correctas", "quiz_incorrectas"]:
        session.pop(key, None)

    return render_template(
        "quiz/summary.html",
        summary=summary_data,
        library=library,
    )
