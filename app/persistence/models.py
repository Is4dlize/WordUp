"""
WordUp - Modelos de la base de datos
Capa de persistencia: define la estructura de las tablas en SQLite.

Cada clase aquí representa una tabla. SQLAlchemy se encarga de
traducir estas clases a SQL automáticamente — no tienes que
escribir CREATE TABLE ni nada parecido.
"""

from datetime import datetime
from app import db


class Library(db.Model):
    """
    Representa una biblioteca de vocabulario.
    Puede ser predefinida (básico, intermedio, avanzado)
    o personal del usuario (tipo='usuario').

    Relaciones:
        words    → lista de Word que pertenecen a esta biblioteca
        sessions → lista de QuizSession registradas en esta biblioteca
    """
    __tablename__ = "library"

    id          = db.Column(db.Integer, primary_key=True)
    nombre      = db.Column(db.String(100), nullable=False)
    tipo        = db.Column(db.String(20), nullable=False)   # 'predefinida' | 'usuario'
    descripcion = db.Column(db.String(255), nullable=True)

    # Relaciones: SQLAlchemy conecta automáticamente Library con
    # sus Word y QuizSession a través de la llave foránea library_id.
    # backref='library' crea el atributo inverso: word.library
    words    = db.relationship("Word", backref="library", lazy=True,
                               cascade="all, delete-orphan")
    sessions = db.relationship("QuizSession", backref="library", lazy=True,
                               cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Library '{self.nombre}' ({self.tipo})>"

    def dominio_promedio(self):
        """
        Calcula el porcentaje de dominio promedio de todas
        las palabras de esta biblioteca.
        Retorna 0.0 si no hay palabras.
        """
        if not self.words:
            return 0.0
        total = sum(w.porcentaje_dominio for w in self.words)
        return round(total / len(self.words), 1)

    def to_dict(self):
        """Convierte la biblioteca a diccionario (útil para JSON)."""
        return {
            "id":          self.id,
            "nombre":      self.nombre,
            "tipo":        self.tipo,
            "descripcion": self.descripcion,
            "total_words": len(self.words),
            "dominio":     self.dominio_promedio(),
        }


class Word(db.Model):
    """
    Representa una palabra dentro de una biblioteca.
    Guarda la traducción y el historial de práctica
    (aciertos, errores, porcentaje de dominio).

    El campo porcentaje_dominio se recalcula cada vez que
    el usuario responde en el quiz.
    """
    __tablename__ = "word"

    id                = db.Column(db.Integer, primary_key=True)
    library_id        = db.Column(db.Integer, db.ForeignKey("library.id"),
                                  nullable=False)
    english           = db.Column(db.String(150), nullable=False)
    spanish           = db.Column(db.String(150), nullable=False)
    categoria         = db.Column(db.String(80), nullable=True)
    veces_correcta    = db.Column(db.Integer, default=0, nullable=False)
    veces_incorrecta  = db.Column(db.Integer, default=0, nullable=False)
    porcentaje_dominio = db.Column(db.Float, default=0.0, nullable=False)
    fecha_agregada    = db.Column(db.DateTime, default=datetime.utcnow,
                                  nullable=False)

    def __repr__(self):
        return f"<Word '{self.english}' → '{self.spanish}'>"

    def recalcular_dominio(self):
        """
        Recalcula el porcentaje de dominio basado en los
        aciertos y errores acumulados.

        Fórmula: correctas / (correctas + incorrectas) × 100
        Si nunca se ha practicado, el dominio es 0.
        """
        total = self.veces_correcta + self.veces_incorrecta
        if total == 0:
            self.porcentaje_dominio = 0.0
        else:
            self.porcentaje_dominio = round(
                (self.veces_correcta / total) * 100, 1
            )

    def registrar_respuesta(self, correcta: bool):
        """
        Registra una respuesta del usuario y actualiza el dominio.
        correcta=True  → el usuario sabía la palabra
        correcta=False → el usuario no la sabía
        """
        if correcta:
            self.veces_correcta += 1
        else:
            self.veces_incorrecta += 1
        self.recalcular_dominio()

    def to_dict(self):
        """Convierte la palabra a diccionario (útil para JSON y vistas)."""
        return {
            "id":                 self.id,
            "library_id":         self.library_id,
            "english":            self.english,
            "spanish":            self.spanish,
            "categoria":          self.categoria,
            "veces_correcta":     self.veces_correcta,
            "veces_incorrecta":   self.veces_incorrecta,
            "porcentaje_dominio": self.porcentaje_dominio,
            "fecha_agregada":     self.fecha_agregada.strftime("%Y-%m-%d"),
        }


class QuizSession(db.Model):
    """
    Registra el historial de cada sesión de práctica.
    Cada vez que el usuario termina un quiz, se guarda
    un registro aquí con el resultado.

    Permite mostrar el historial y las tendencias de progreso.
    """
    __tablename__ = "quiz_session"

    id          = db.Column(db.Integer, primary_key=True)
    library_id  = db.Column(db.Integer, db.ForeignKey("library.id"),
                            nullable=False)
    total_cards = db.Column(db.Integer, nullable=False)
    correctas   = db.Column(db.Integer, nullable=False)
    incorrectas = db.Column(db.Integer, nullable=False)
    fecha       = db.Column(db.DateTime, default=datetime.utcnow,
                            nullable=False)

    def __repr__(self):
        return (f"<QuizSession library={self.library_id} "
                f"{self.correctas}/{self.total_cards}>")

    def porcentaje(self):
        """Porcentaje de aciertos de esta sesión."""
        if self.total_cards == 0:
            return 0.0
        return round((self.correctas / self.total_cards) * 100, 1)

    def to_dict(self):
        return {
            "id":           self.id,
            "library_id":   self.library_id,
            "total_cards":  self.total_cards,
            "correctas":    self.correctas,
            "incorrectas":  self.incorrectas,
            "porcentaje":   self.porcentaje(),
            "fecha":        self.fecha.strftime("%Y-%m-%d %H:%M"),
        }
