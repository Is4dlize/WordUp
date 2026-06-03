"""
WordUp - Estrategias de selección de biblioteca
Capa de lógica de negocio: patrón Strategy.

Cada estrategia sabe cómo obtener las palabras de su biblioteca.
FlashcardService recibe cualquiera de ellas sin usar condicionales
(if biblioteca == 'basico'...). Si en el futuro agregas un nuevo
nivel, solo creas una nueva clase — no tocas el servicio.

Principio abierto/cerrado (SOLID): abierto para extensión,
cerrado para modificación.
"""

from abc import ABC, abstractmethod
from app.persistence.models import Library, Word


class LibraryStrategy(ABC):
    """
    Interfaz base para todas las estrategias de biblioteca.
    Toda estrategia concreta debe implementar get_words().
    """

    @abstractmethod
    def get_library(self) -> Library | None:
        """Retorna el objeto Library correspondiente a esta estrategia."""
        pass

    @abstractmethod
    def get_words(self, limit: int = 20) -> list[Word]:
        """
        Retorna las palabras de esta biblioteca ordenadas por
        menor dominio primero (las más difíciles al frente).
        """
        pass

    def get_name(self) -> str:
        """Retorna el nombre visible de la biblioteca."""
        library = self.get_library()
        return library.nombre if library else "Desconocida"


class BasicoStrategy(LibraryStrategy):
    """Estrategia para la biblioteca de nivel básico (A1-A2)."""

    def get_library(self) -> Library | None:
        return Library.query.filter_by(nombre="Básico").first()

    def get_words(self, limit: int = 20) -> list[Word]:
        library = self.get_library()
        if not library:
            return []
        return (
            Word.query
            .filter_by(library_id=library.id)
            .order_by(Word.porcentaje_dominio.asc())
            .limit(limit)
            .all()
        )


class IntermedioStrategy(LibraryStrategy):
    """Estrategia para la biblioteca de nivel intermedio (B1-B2)."""

    def get_library(self) -> Library | None:
        return Library.query.filter_by(nombre="Intermedio").first()

    def get_words(self, limit: int = 20) -> list[Word]:
        library = self.get_library()
        if not library:
            return []
        return (
            Word.query
            .filter_by(library_id=library.id)
            .order_by(Word.porcentaje_dominio.asc())
            .limit(limit)
            .all()
        )


class AvanzadoStrategy(LibraryStrategy):
    """Estrategia para la biblioteca de nivel avanzado (C1-C2)."""

    def get_library(self) -> Library | None:
        return Library.query.filter_by(nombre="Avanzado").first()

    def get_words(self, limit: int = 20) -> list[Word]:
        library = self.get_library()
        if not library:
            return []
        return (
            Word.query
            .filter_by(library_id=library.id)
            .order_by(Word.porcentaje_dominio.asc())
            .limit(limit)
            .all()
        )


class MisPalabrasStrategy(LibraryStrategy):
    """Estrategia para la biblioteca personal del usuario."""

    def get_library(self) -> Library | None:
        return Library.query.filter_by(tipo="usuario").first()

    def get_words(self, limit: int = 20) -> list[Word]:
        library = self.get_library()
        if not library:
            return []
        return (
            Word.query
            .filter_by(library_id=library.id)
            .order_by(Word.porcentaje_dominio.asc())
            .limit(limit)
            .all()
        )


# Mapa de library_id → estrategia correspondiente.
# Las rutas lo usan para instanciar la estrategia correcta
# a partir del ID que llega por URL.
def get_strategy_for_library(library_id: int) -> LibraryStrategy | None:
    """
    Retorna la instancia de estrategia correcta dado un library_id.
    Retorna None si el ID no corresponde a ninguna biblioteca conocida.
    """
    from app.persistence.models import Library as Lib
    library = Lib.query.get(library_id)
    if not library:
        return None

    strategies = {
        "Básico":      BasicoStrategy,
        "Intermedio":  IntermedioStrategy,
        "Avanzado":    AvanzadoStrategy,
    }

    # Las bibliotecas predefinidas se mapean por nombre
    if library.nombre in strategies:
        return strategies[library.nombre]()

    # La biblioteca personal se mapea por tipo
    if library.tipo == "usuario":
        return MisPalabrasStrategy()

    return None
