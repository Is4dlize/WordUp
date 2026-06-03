"""
WordUp - WordRepository
Capa de persistencia: patrón Repository.

Responsabilidad única: centraliza TODO el acceso a la tabla Word.
Ninguna ruta ni servicio debe tocar Word.query directamente.
Si en el futuro cambias de SQLite a PostgreSQL, solo modificas
este archivo — el resto de la app no se entera.
"""

from app import db
from app.persistence.models import Word, Library


class WordRepository:
    """
    Repositorio de palabras.

    Encapsula las operaciones de base de datos sobre Word.
    Recibe y retorna objetos del dominio (Word, listas de Word)
    — nunca SQL crudo ni diccionarios sin tipado.
    """

    # ----------------------------------------------------------
    # Consultas (lectura)
    # ----------------------------------------------------------

    @staticmethod
    def get_all_by_library(library_id: int) -> list[Word]:
        """
        Retorna todas las palabras de una biblioteca,
        ordenadas alfabéticamente por la palabra en inglés.
        """
        return (
            Word.query
            .filter_by(library_id=library_id)
            .order_by(Word.english.asc())
            .all()
        )

    @staticmethod
    def get_by_id(word_id: int) -> Word | None:
        """
        Retorna una palabra por su ID.
        Retorna None si no existe.
        """
        return Word.query.get(word_id)

    @staticmethod
    def get_by_dominio_asc(library_id: int, limit: int = 20) -> list[Word]:
        """
        Retorna palabras ordenadas por menor dominio primero.
        Lo usará FlashcardService en la Fase 4 para priorizar
        las palabras más difíciles en el quiz.
        """
        return (
            Word.query
            .filter_by(library_id=library_id)
            .order_by(Word.porcentaje_dominio.asc())
            .limit(limit)
            .all()
        )

    @staticmethod
    def search(query: str, library_id: int) -> list[Word]:
        """
        Busca palabras cuyo inglés o español contenga el texto.
        Útil para el buscador en la lista de palabras.
        """
        pattern = f"%{query}%"
        return (
            Word.query
            .filter(
                Word.library_id == library_id,
                db.or_(
                    Word.english.ilike(pattern),
                    Word.spanish.ilike(pattern),
                )
            )
            .order_by(Word.english.asc())
            .all()
        )

    # ----------------------------------------------------------
    # Escritura
    # ----------------------------------------------------------

    @staticmethod
    def add(library_id: int, english: str, spanish: str,
            categoria: str | None = None) -> Word:
        """
        Crea una nueva palabra en la biblioteca indicada.

        Args:
            library_id: ID de la biblioteca destino
            english:    palabra en inglés
            spanish:    traducción al español
            categoria:  categoría opcional (verbo, sustantivo, etc.)

        Returns:
            La nueva instancia de Word guardada en la BD.
        """
        word = Word(
            library_id=library_id,
            english=english.strip().lower(),
            spanish=spanish.strip().lower(),
            categoria=categoria.strip() if categoria else None,
        )
        db.session.add(word)
        db.session.commit()
        return word

    @staticmethod
    def update(word_id: int, english: str, spanish: str,
               categoria: str | None = None) -> Word | None:
        """
        Actualiza los campos de una palabra existente.

        Retorna la palabra actualizada o None si no existe.
        """
        word = Word.query.get(word_id)
        if not word:
            return None

        word.english  = english.strip().lower()
        word.spanish  = spanish.strip().lower()
        word.categoria = categoria.strip() if categoria else None
        db.session.commit()
        return word

    @staticmethod
    def delete(word_id: int) -> bool:
        """
        Elimina una palabra por su ID.

        Retorna True si se eliminó, False si no existía.
        """
        word = Word.query.get(word_id)
        if not word:
            return False
        db.session.delete(word)
        db.session.commit()
        return True

    @staticmethod
    def count_by_library(library_id: int) -> int:
        """Retorna el número de palabras en una biblioteca."""
        return Word.query.filter_by(library_id=library_id).count()
