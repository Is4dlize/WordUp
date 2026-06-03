"""
WordUp - Rutas de palabras
Capa de interfaz: define las URLs para gestionar la biblioteca personal.

Responsabilidad única: recibir la petición HTTP, llamar al repositorio
y devolver la respuesta (redirect o render_template).
Las rutas NO hacen consultas a la BD directamente — eso es
trabajo del WordRepository.
"""

from flask import (Blueprint, render_template, request,
                   redirect, url_for, flash)
from app.persistence.word_repository import WordRepository
from app.persistence.models import Library

words_bp = Blueprint("words", __name__, url_prefix="/words")


def _get_user_library() -> Library:
    """
    Obtiene la biblioteca personal del usuario (tipo='usuario').
    Función auxiliar privada usada en todas las rutas de este módulo.
    """
    return Library.query.filter_by(tipo="usuario").first()


# ----------------------------------------------------------
# Listar palabras
# ----------------------------------------------------------

@words_bp.route("/")
def list_words():
    """
    GET /words/
    Muestra todas las palabras de la biblioteca personal.
    Soporta búsqueda por query string: /words/?q=run
    """
    library = _get_user_library()
    query   = request.args.get("q", "").strip()

    if query:
        words = WordRepository.search(query, library.id)
    else:
        words = WordRepository.get_all_by_library(library.id)

    return render_template(
        "words/list.html",
        words=words,
        library=library,
        query=query,
        total=WordRepository.count_by_library(library.id),
    )


# ----------------------------------------------------------
# Agregar palabra
# ----------------------------------------------------------

@words_bp.route("/add", methods=["GET", "POST"])
def add_word():
    """
    GET  /words/add → muestra el formulario vacío
    POST /words/add → procesa el formulario y crea la palabra
    """
    library = _get_user_library()

    if request.method == "POST":
        english   = request.form.get("english", "").strip()
        spanish   = request.form.get("spanish", "").strip()
        categoria = request.form.get("categoria", "").strip()

        # Validación básica: los campos obligatorios no pueden estar vacíos
        if not english or not spanish:
            flash("Los campos inglés y español son obligatorios.", "error")
            return render_template("words/form.html", library=library,
                                   action="add", word=None)

        WordRepository.add(library.id, english, spanish, categoria)
        flash(f'Palabra "{english}" agregada correctamente.', "success")
        return redirect(url_for("words.list_words"))

    return render_template("words/form.html", library=library,
                           action="add", word=None)


# ----------------------------------------------------------
# Editar palabra
# ----------------------------------------------------------

@words_bp.route("/edit/<int:word_id>", methods=["GET", "POST"])
def edit_word(word_id):
    """
    GET  /words/edit/<id> → muestra el formulario con datos actuales
    POST /words/edit/<id> → procesa el formulario y actualiza la palabra
    """
    library = _get_user_library()
    word    = WordRepository.get_by_id(word_id)

    # Si la palabra no existe o no pertenece a la biblioteca personal,
    # redirigimos con un mensaje de error
    if not word or word.library_id != library.id:
        flash("Palabra no encontrada.", "error")
        return redirect(url_for("words.list_words"))

    if request.method == "POST":
        english   = request.form.get("english", "").strip()
        spanish   = request.form.get("spanish", "").strip()
        categoria = request.form.get("categoria", "").strip()

        if not english or not spanish:
            flash("Los campos inglés y español son obligatorios.", "error")
            return render_template("words/form.html", library=library,
                                   action="edit", word=word)

        WordRepository.update(word_id, english, spanish, categoria)
        flash(f'Palabra "{english}" actualizada correctamente.', "success")
        return redirect(url_for("words.list_words"))

    return render_template("words/form.html", library=library,
                           action="edit", word=word)


# ----------------------------------------------------------
# Eliminar palabra
# ----------------------------------------------------------

@words_bp.route("/delete/<int:word_id>", methods=["GET", "POST"])
def delete_word(word_id):
    """
    GET  /words/delete/<id> → muestra confirmación antes de eliminar
    POST /words/delete/<id> → elimina la palabra definitivamente
    """
    library = _get_user_library()
    word    = WordRepository.get_by_id(word_id)

    if not word or word.library_id != library.id:
        flash("Palabra no encontrada.", "error")
        return redirect(url_for("words.list_words"))

    if request.method == "POST":
        english = word.english
        WordRepository.delete(word_id)
        flash(f'Palabra "{english}" eliminada.', "success")
        return redirect(url_for("words.list_words"))

    return render_template("words/confirm_delete.html",
                           word=word, library=library)
