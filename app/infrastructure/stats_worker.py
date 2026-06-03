"""
WordUp - StatsWorker
Capa de infraestructura: concurrencia.

StatsWorker es un Thread daemon que corre en segundo plano
mientras la app Flask atiende peticiones normalmente.
Cada `interval` segundos recalcula el dominio promedio de
todas las bibliotecas y guarda el resultado en stats.json.

Por qué daemon=True:
  Cuando Flask se cierra, el hilo daemon se cierra automáticamente
  sin necesitar un join() explícito. Es el comportamiento correcto
  para tareas en segundo plano que no deben bloquear el cierre.

Por qué no usa SQLAlchemy directamente:
  El worker corre en un hilo separado. SQLAlchemy no comparte
  sesiones entre hilos, por eso usamos app.app_context() para
  crear un contexto propio en cada ciclo de trabajo.
"""

import threading
import time
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class StatsWorker(threading.Thread):
    """
    Hilo en segundo plano que recalcula estadísticas globales.

    Hereda de threading.Thread y sobreescribe run() con
    el bucle de trabajo. Se arranca una sola vez desde create_app().
    """

    def __init__(self, app, interval: int = 60):
        """
        Args:
            app:      instancia de la aplicación Flask
                      (necesaria para el app_context en el hilo)
            interval: segundos entre cada recálculo (default 60)
        """
        super().__init__()
        self.app      = app
        self.interval = interval
        self.daemon   = True    # se cierra cuando cierra Flask
        self._stop_event = threading.Event()

    def stop(self) -> None:
        """Señala al hilo que debe detenerse en el próximo ciclo."""
        self._stop_event.set()

    def run(self) -> None:
        """
        Bucle principal del hilo.
        Se ejecuta en cuanto se llama worker.start().
        Espera `interval` segundos, recalcula y repite.
        """
        logger.info("⚙️  StatsWorker iniciado (intervalo: %ds)", self.interval)
        print(f"⚙️  StatsWorker iniciado — recalcula cada {self.interval}s")

        # Primer cálculo inmediato al arrancar
        self._calculate()

        while not self._stop_event.is_set():
            # Espera el intervalo en fragmentos de 1s
            # para poder responder rápido a stop()
            for _ in range(self.interval):
                if self._stop_event.is_set():
                    break
                time.sleep(1)

            if not self._stop_event.is_set():
                self._calculate()

        logger.info("⚙️  StatsWorker detenido.")

    def _calculate(self) -> None:
        """
        Recalcula estadísticas de todas las bibliotecas
        y las guarda en stats.json.

        Usa app.app_context() para acceder a SQLAlchemy
        desde el hilo secundario de forma segura.
        """
        try:
            with self.app.app_context():
                from app.persistence.models import Library, Word
                from app.infrastructure.config_manager import ConfigManager

                libraries = Library.query.all()
                stats_data = {"libraries": {}}

                for lib in libraries:
                    words = Word.query.filter_by(library_id=lib.id).all()
                    total = len(words)

                    if total == 0:
                        lib_stats = {
                            "nombre":    lib.nombre,
                            "total":     0,
                            "dominadas": 0,
                            "dominio":   0.0,
                            "practicadas": 0,
                        }
                    else:
                        dominadas   = sum(
                            1 for w in words if w.porcentaje_dominio >= 80
                        )
                        dominio_avg = round(
                            sum(w.porcentaje_dominio for w in words) / total, 1
                        )
                        practicadas = sum(
                            1 for w in words
                            if (w.veces_correcta + w.veces_incorrecta) > 0
                        )
                        lib_stats = {
                            "nombre":     lib.nombre,
                            "total":      total,
                            "dominadas":  dominadas,
                            "dominio":    dominio_avg,
                            "practicadas": practicadas,
                        }

                    stats_data["libraries"][str(lib.id)] = lib_stats

                ConfigManager.save_stats(stats_data)
                print(
                    f"⚙️  Stats actualizadas — "
                    f"{datetime.now().strftime('%H:%M:%S')}"
                )

        except Exception as e:
            # El worker nunca debe crashear el servidor por un error
            # de cálculo — simplemente lo registra y continúa
            logger.error("StatsWorker error: %s", e)
            print(f"⚠️  StatsWorker error: {e}")
