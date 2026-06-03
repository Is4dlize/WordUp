"""
WordUp - CsvLoader
Capa de infraestructura: lee archivos CSV y los inserta en la base de datos.

Responsabilidad única: este módulo solo sabe cómo leer CSV
y convertir cada fila en un objeto Word. No conoce Flask,
no conoce rutas, no conoce lógica de negocio.

Se ejecuta una sola vez al iniciar la app, solo si las
bibliotecas predefinidas no existen todavía en la BD.
"""

import csv
import os
from app.persistence.models import Library, Word


# Ruta a la carpeta de archivos CSV.
# os.path.abspath asegura que funcione sin importar desde
# dónde se ejecute el programa.
CSV_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..", "data", "csv")
)

# Definición de las tres bibliotecas predefinidas.
# Cada diccionario contiene:
#   - nombre:     nombre visible al usuario
#   - tipo:       siempre 'predefinida' para estas tres
#   - descripcion: texto descriptivo
#   - archivo:    nombre del CSV en data/csv/
PREDEFINED_LIBRARIES = [
    {
        "nombre":      "Básico",
        "tipo":        "predefinida",
        "descripcion": "Vocabulario esencial del día a día. Nivel A1-A2.",
        "archivo":     "basic.csv",
    },
    {
        "nombre":      "Intermedio",
        "tipo":        "predefinida",
        "descripcion": "Amplía tu vocabulario. Nivel B1-B2.",
        "archivo":     "intermediate.csv",
    },
    {
        "nombre":      "Avanzado",
        "tipo":        "predefinida",
        "descripcion": "Domina el idioma. Nivel C1-C2.",
        "archivo":     "advanced.csv",
    },
]


def load_library(db, csv_path: str, nombre: str, tipo: str,
                 descripcion: str) -> Library:
    """
    Carga una biblioteca desde un archivo CSV si no existe aún.

    Primero verifica si ya existe una biblioteca con ese nombre.
    Si existe, no hace nada (evita duplicados al reiniciar la app).
    Si no existe, crea la Library y todas sus Word en la BD.

    Formato esperado del CSV (con encabezado):
        english,spanish,categoria

    Args:
        db:          instancia de SQLAlchemy
        csv_path:    ruta absoluta al archivo CSV
        nombre:      nombre de la biblioteca
        tipo:        'predefinida' o 'usuario'
        descripcion: texto descriptivo

    Returns:
        La instancia de Library (nueva o existente).
    """
    # Si ya existe, no volvemos a cargar
    existing = Library.query.filter_by(nombre=nombre).first()
    if existing:
        return existing

    # Crear la biblioteca
    library = Library(nombre=nombre, tipo=tipo, descripcion=descripcion)
    db.session.add(library)
    db.session.flush()  # genera el ID sin hacer commit todavía

    # Leer el CSV y crear cada palabra
    palabras_cargadas = 0
    try:
        with open(csv_path, encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                # strip() elimina espacios accidentales
                english   = row.get("english", "").strip()
                spanish   = row.get("spanish", "").strip()
                categoria = row.get("categoria", "").strip()

                # Ignorar filas vacías o incompletas
                if not english or not spanish:
                    continue

                word = Word(
                    library_id=library.id,
                    english=english,
                    spanish=spanish,
                    categoria=categoria if categoria else None,
                )
                db.session.add(word)
                palabras_cargadas += 1

        db.session.commit()
        print(f"  ✅ '{nombre}' — {palabras_cargadas} palabras cargadas")

    except FileNotFoundError:
        # Si el CSV no existe, creamos la biblioteca vacía igualmente
        db.session.commit()
        print(f"  ⚠️  '{nombre}' — CSV no encontrado en {csv_path}")

    return library


def seed_predefined_libraries(db) -> None:
    """
    Crea las tres bibliotecas predefinidas si no existen.
    También crea la biblioteca personal 'Mis palabras' del usuario.

    Se llama una sola vez al iniciar la app desde create_app().
    """
    print("🌱 Verificando bibliotecas predefinidas...")

    # Cargar las tres bibliotecas desde sus CSV
    for lib_def in PREDEFINED_LIBRARIES:
        csv_path = os.path.join(CSV_DIR, lib_def["archivo"])
        load_library(
            db=db,
            csv_path=csv_path,
            nombre=lib_def["nombre"],
            tipo=lib_def["tipo"],
            descripcion=lib_def["descripcion"],
        )

    # Crear la biblioteca personal del usuario si no existe
    mis_palabras = Library.query.filter_by(tipo="usuario").first()
    if not mis_palabras:
        mis_palabras = Library(
            nombre="Mis palabras",
            tipo="usuario",
            descripcion="Tu biblioteca personal de vocabulario.",
        )
        db.session.add(mis_palabras)
        db.session.commit()
        print("  ✅ 'Mis palabras' — biblioteca personal creada")

    print("✅ Bibliotecas listas.\n")
