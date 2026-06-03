"""
WordUp - ConfigManager
Capa de infraestructura: serialización y deserialización en JSON.

Responsabilidad única: leer y escribir los archivos JSON del proyecto.
  - config.json → preferencias del usuario (última biblioteca activa)
  - stats.json  → estadísticas globales calculadas por StatsWorker

Por qué JSON y no solo la BD:
  - config.json persiste preferencias que no son "datos" de vocabulario
  - stats.json permite que el hilo escriba y Flask lea sin
    necesidad de una consulta SQL en cada petición de la pantalla
    de inicio, desacoplando la lectura del cálculo.
"""

import json
import os
from datetime import datetime


# Rutas absolutas a los archivos JSON
DATA_DIR    = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..", "data")
)
CONFIG_FILE = os.path.join(DATA_DIR, "config.json")
STATS_FILE  = os.path.join(DATA_DIR, "stats.json")

# Valores por defecto para cuando los archivos no existen todavía
DEFAULT_CONFIG = {
    "last_library_id": None,
    "created_at": None,
}

DEFAULT_STATS = {
    "libraries": {},
    "last_updated": None,
}


class ConfigManager:
    """
    Gestiona la persistencia de configuración y estadísticas en JSON.

    Todos los métodos son estáticos: no necesitas instanciar la clase,
    simplemente llamas ConfigManager.load_config() desde cualquier módulo.
    """

    # ----------------------------------------------------------
    # Configuración del usuario (config.json)
    # ----------------------------------------------------------

    @staticmethod
    def load_config() -> dict:
        """
        Carga config.json y retorna su contenido como diccionario.
        Si el archivo no existe, retorna DEFAULT_CONFIG y lo crea.
        """
        if not os.path.exists(CONFIG_FILE):
            ConfigManager.save_config(DEFAULT_CONFIG)
            return DEFAULT_CONFIG.copy()

        try:
            with open(CONFIG_FILE, encoding="utf-8") as f:
                data = json.load(f)
            # Combinar con defaults para garantizar todas las claves
            return {**DEFAULT_CONFIG, **data}
        except (json.JSONDecodeError, IOError):
            # Si el archivo está corrupto, volver a los defaults
            ConfigManager.save_config(DEFAULT_CONFIG)
            return DEFAULT_CONFIG.copy()

    @staticmethod
    def save_config(config: dict) -> None:
        """
        Guarda el diccionario de configuración en config.json.
        Crea el directorio data/ si no existe.
        """
        os.makedirs(DATA_DIR, exist_ok=True)
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(config, f, indent=2, ensure_ascii=False)

    @staticmethod
    def set_last_library(library_id: int) -> None:
        """
        Guarda la última biblioteca usada por el usuario.
        Se llama al iniciar un quiz.
        """
        config = ConfigManager.load_config()
        config["last_library_id"] = library_id
        ConfigManager.save_config(config)

    @staticmethod
    def get_last_library_id() -> int | None:
        """Retorna el ID de la última biblioteca usada."""
        config = ConfigManager.load_config()
        return config.get("last_library_id")

    # ----------------------------------------------------------
    # Estadísticas globales (stats.json)
    # ----------------------------------------------------------

    @staticmethod
    def load_stats() -> dict:
        """
        Carga stats.json y retorna su contenido.
        Si no existe, retorna DEFAULT_STATS.
        """
        if not os.path.exists(STATS_FILE):
            return DEFAULT_STATS.copy()

        try:
            with open(STATS_FILE, encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return DEFAULT_STATS.copy()

    @staticmethod
    def save_stats(stats: dict) -> None:
        """
        Guarda el diccionario de estadísticas en stats.json.
        Agrega el timestamp de última actualización.
        """
        os.makedirs(DATA_DIR, exist_ok=True)
        stats["last_updated"] = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
        with open(STATS_FILE, "w", encoding="utf-8") as f:
            json.dump(stats, f, indent=2, ensure_ascii=False)

    @staticmethod
    def get_library_stats(library_id: int) -> dict:
        """
        Retorna las estadísticas de una biblioteca desde stats.json.
        Retorna un diccionario vacío si no hay datos todavía.
        """
        stats = ConfigManager.load_stats()
        return stats.get("libraries", {}).get(str(library_id), {})

    @staticmethod
    def export_progress() -> dict:
        """
        Exporta el progreso completo del usuario como diccionario.
        Combina config.json y stats.json en un solo objeto.
        Útil para la funcionalidad de exportar en la Fase 8.
        """
        return {
            "config":       ConfigManager.load_config(),
            "stats":        ConfigManager.load_stats(),
            "exported_at":  datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S"),
        }
