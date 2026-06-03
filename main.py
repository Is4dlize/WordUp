"""
WordUp - Punto de entrada
Ejecuta este archivo para iniciar el servidor Flask.
Desde la terminal: python main.py
"""

from app import create_app

app = create_app()

if __name__ == "__main__":
    # debug=True recarga el servidor automáticamente
    # cuando guardas cambios en el código.
    # Nunca uses debug=True en producción.
    app.run(debug=True)
