"""
WordUp - FlashcardService
Capa de lógica de negocio: orquesta el quiz de flashcards.

FlashcardService no sabe qué biblioteca está activa.
Recibe una LibraryStrategy y trabaja con lo que ella retorna.
Esto es el patrón Strategy en funcionamiento.

El estado de la sesión activa se guarda en memoria (diccionario).
En la Fase 5 se persistirá también en JSON.
"""

import random
from app.business_logic.strategies import LibraryStrategy
from app.persistence.models import QuizSession
from app import db


class FlashcardService:
    """
    Servicio del quiz de flashcards.

    Maneja el flujo completo de una sesión:
    1. Obtiene las palabras de la estrategia activa
    2. Las mezcla aleatoriamente manteniendo el orden por dominio
    3. Registra cada respuesta del usuario
    4. Guarda el resumen al finalizar
    """

    def __init__(self, strategy: LibraryStrategy):
        """
        Args:
            strategy: instancia de LibraryStrategy que define
                      de qué biblioteca se obtienen las palabras.
        """
        self.strategy  = strategy
        self.library   = strategy.get_library()
        self._words    = []       # palabras de esta sesión
        self._index    = 0        # posición actual en la lista
        self._correctas   = 0
        self._incorrectas = 0

    # ----------------------------------------------------------
    # Inicialización de sesión
    # ----------------------------------------------------------

    def start_session(self, limit: int = 20) -> bool:
        """
        Carga las palabras para la sesión actual.

        Estrategia de selección:
        - Toma hasta `limit` palabras ordenadas por menor dominio
        - Añade algo de aleatoriedad para que no sea siempre
          exactamente el mismo orden (mezcla los últimos 5)

        Returns:
            True si hay palabras disponibles, False si la biblioteca
            está vacía.
        """
        words = self.strategy.get_words(limit=limit)
        if not words:
            return False

        # Mezcla suave: shuffle completo si son pocas palabras,
        # si son muchas mantiene las más difíciles al frente
        # pero añade algo de variedad
        if len(words) <= 10:
            random.shuffle(words)
        else:
            # Las primeras 15 se mantienen por dominio (las más difíciles)
            # el resto se mezcla
            hard   = words[:15]
            rest   = words[15:]
            random.shuffle(rest)
            words  = hard + rest

        self._words    = words
        self._index    = 0
        self._correctas   = 0
        self._incorrectas = 0
        return True

    # ----------------------------------------------------------
    # Navegación del quiz
    # ----------------------------------------------------------

    def get_current_card(self) -> dict | None:
        """
        Retorna la tarjeta actual como diccionario.
        Retorna None si la sesión terminó.
        """
        if self._index >= len(self._words):
            return None

        word = self._words[self._index]
        return {
            "word_id":    word.id,
            "english":    word.english,
            "spanish":    word.spanish,
            "categoria":  word.categoria,
            "dominio":    word.porcentaje_dominio,
            "card_num":   self._index + 1,
            "total":      len(self._words),
        }

    def register_answer(self, word_id: int, correcta: bool) -> None:
        """
        Registra la respuesta del usuario para la tarjeta actual
        y avanza al siguiente.

        Args:
            word_id:  ID de la palabra que se respondió
            correcta: True si el usuario la sabía, False si no
        """
        from app.persistence.word_repository import WordRepository

        word = WordRepository.get_by_id(word_id)
        if word:
            word.registrar_respuesta(correcta)
            db.session.commit()

        if correcta:
            self._correctas += 1
        else:
            self._incorrectas += 1

        self._index += 1

    def is_finished(self) -> bool:
        """Retorna True si ya se respondieron todas las tarjetas."""
        return self._index >= len(self._words)

    # ----------------------------------------------------------
    # Resumen de sesión
    # ----------------------------------------------------------

    def get_summary(self) -> dict:
        """
        Retorna el resumen de la sesión actual.
        Se llama al finalizar el quiz.
        """
        total = self._correctas + self._incorrectas
        porcentaje = round(
            (self._correctas / total * 100) if total > 0 else 0, 1
        )
        return {
            "library_nombre": self.strategy.get_name(),
            "library_id":     self.library.id if self.library else None,
            "total":          total,
            "correctas":      self._correctas,
            "incorrectas":    self._incorrectas,
            "porcentaje":     porcentaje,
        }

    def save_session(self) -> QuizSession:
        """
        Guarda el resumen de la sesión en la tabla QuizSession.
        Se llama una vez al terminar el quiz.
        """
        summary = self.get_summary()
        session = QuizSession(
            library_id  = summary["library_id"],
            total_cards = summary["total"],
            correctas   = summary["correctas"],
            incorrectas = summary["incorrectas"],
        )
        db.session.add(session)
        db.session.commit()
        return session

    # ----------------------------------------------------------
    # Estadísticas de progreso
    # ----------------------------------------------------------

    @staticmethod
    def get_library_stats(library_id: int) -> dict:
        """
        Calcula estadísticas generales de una biblioteca.
        Usado en la pantalla de inicio para mostrar el progreso.
        """
        from app.persistence.models import Word, Library

        library = Library.query.get(library_id)
        if not library:
            return {}

        words = Word.query.filter_by(library_id=library_id).all()
        total = len(words)
        if total == 0:
            return {
                "total":     0,
                "dominadas": 0,
                "dominio":   0.0,
            }

        # Palabra "dominada" = dominio >= 80%
        dominadas = sum(1 for w in words if w.porcentaje_dominio >= 80)
        dominio_promedio = round(
            sum(w.porcentaje_dominio for w in words) / total, 1
        )

        return {
            "total":     total,
            "dominadas": dominadas,
            "dominio":   dominio_promedio,
        }
