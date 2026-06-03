"""
WordUp - Pruebas básicas
Verifica que las rutas principales responden correctamente
y que la lógica del repositorio y los modelos funciona.

Ejecutar con:
    python -m pytest tests/ -v
"""

import pytest
from app import create_app, db as _db
from app.persistence.models import Library, Word, QuizSession


# ----------------------------------------------------------
# Configuración del entorno de pruebas
# ----------------------------------------------------------

@pytest.fixture
def app():
    """
    Crea una instancia de la app con BD en memoria para pruebas.
    La BD se destruye al terminar cada prueba.
    """
    test_app = create_app()
    test_app.config["TESTING"] = True
    test_app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"
    test_app.config["WTF_CSRF_ENABLED"] = False

    with test_app.app_context():
        _db.create_all()
        from app.infrastructure.csv_loader import seed_predefined_libraries
        seed_predefined_libraries(_db)
        yield test_app
        _db.drop_all()


@pytest.fixture
def client(app):
    """Cliente HTTP de pruebas."""
    return app.test_client()


# ----------------------------------------------------------
# Pruebas de rutas HTTP
# ----------------------------------------------------------

def test_index_ok(client):
    """La pantalla de inicio carga correctamente."""
    r = client.get("/")
    assert r.status_code == 200
    assert "WordUp".encode() in r.data


def test_library_detail_ok(client, app):
    """La página de detalle de una biblioteca carga correctamente."""
    with app.app_context():
        lib = Library.query.first()
    r = client.get(f"/library/{lib.id}")
    assert r.status_code == 200


def test_library_detail_not_found(client):
    """Un ID inexistente redirige con error."""
    r = client.get("/library/9999")
    assert r.status_code == 302   # redirect al index


def test_words_list_ok(client):
    """La lista de palabras personales carga correctamente."""
    r = client.get("/words/")
    assert r.status_code == 200


def test_add_word_get(client):
    """El formulario de agregar palabra carga correctamente."""
    r = client.get("/words/add")
    assert r.status_code == 200


def test_add_word_post_ok(client):
    """Agregar una palabra redirige al listado."""
    r = client.post("/words/add", data={
        "english":   "test",
        "spanish":   "prueba",
        "categoria": "sustantivo",
    }, follow_redirects=False)
    assert r.status_code == 302


def test_add_word_post_empty(client):
    """Agregar una palabra vacía devuelve el formulario con error."""
    r = client.post("/words/add", data={
        "english": "",
        "spanish": "",
    }, follow_redirects=True)
    assert r.status_code == 200


def test_stats_ok(client):
    """El panel de estadísticas carga correctamente."""
    r = client.get("/stats/")
    assert r.status_code == 200


def test_export_ok(client):
    """La exportación devuelve JSON válido."""
    import json
    r = client.get("/export")
    assert r.status_code == 200
    assert r.content_type == "application/json"
    data = json.loads(r.data)
    assert "libraries_detail" in data
    assert "exported_at" in data


def test_404(client):
    """Una URL inexistente devuelve 404."""
    r = client.get("/esto-no-existe")
    assert r.status_code == 404


# ----------------------------------------------------------
# Pruebas de lógica — WordRepository
# ----------------------------------------------------------

def test_word_repository_add(app):
    """WordRepository.add crea una palabra correctamente."""
    from app.persistence.word_repository import WordRepository
    with app.app_context():
        lib = Library.query.filter_by(tipo="usuario").first()
        w   = WordRepository.add(lib.id, "hello", "hola", "saludo")
        assert w.id is not None
        assert w.english == "hello"
        assert w.spanish == "hola"


def test_word_repository_update(app):
    """WordRepository.update modifica los campos correctamente."""
    from app.persistence.word_repository import WordRepository
    with app.app_context():
        lib = Library.query.filter_by(tipo="usuario").first()
        w   = WordRepository.add(lib.id, "run", "correr", "verbo")
        WordRepository.update(w.id, "running", "corriendo", "verbo")
        updated = WordRepository.get_by_id(w.id)
        assert updated.english == "running"


def test_word_repository_delete(app):
    """WordRepository.delete elimina la palabra correctamente."""
    from app.persistence.word_repository import WordRepository
    with app.app_context():
        lib = Library.query.filter_by(tipo="usuario").first()
        w   = WordRepository.add(lib.id, "bye", "adiós", "saludo")
        wid = w.id
        result = WordRepository.delete(wid)
        assert result is True
        assert WordRepository.get_by_id(wid) is None


def test_word_repository_search(app):
    """WordRepository.search encuentra palabras por texto."""
    from app.persistence.word_repository import WordRepository
    with app.app_context():
        lib = Library.query.filter_by(tipo="usuario").first()
        WordRepository.add(lib.id, "beautiful", "hermoso", "adjetivo")
        results = WordRepository.search("beautiful", lib.id)
        assert len(results) >= 1


# ----------------------------------------------------------
# Pruebas de modelos
# ----------------------------------------------------------

def test_word_registrar_respuesta(app):
    """Word.registrar_respuesta actualiza contadores y dominio."""
    from app.persistence.word_repository import WordRepository
    with app.app_context():
        lib = Library.query.filter_by(tipo="usuario").first()
        w   = WordRepository.add(lib.id, "smart", "inteligente", "adjetivo")
        w.registrar_respuesta(True)
        w.registrar_respuesta(True)
        w.registrar_respuesta(False)
        assert w.veces_correcta   == 2
        assert w.veces_incorrecta == 1
        assert w.porcentaje_dominio == pytest.approx(66.7, abs=0.1)


def test_library_dominio_promedio(app):
    """Library.dominio_promedio retorna 0.0 si no hay palabras practicadas."""
    with app.app_context():
        lib = Library.query.filter_by(tipo="usuario").first()
        assert lib.dominio_promedio() == 0.0


def test_strategy_returns_words(app):
    """Cada estrategia retorna palabras de su biblioteca."""
    from app.business_logic.strategies import (
        BasicoStrategy, IntermedioStrategy,
        AvanzadoStrategy, MisPalabrasStrategy
    )
    with app.app_context():
        for StratClass in [BasicoStrategy, IntermedioStrategy,
                           AvanzadoStrategy]:
            s     = StratClass()
            words = s.get_words(limit=5)
            assert len(words) > 0

        # Mis palabras empieza vacía
        mp = MisPalabrasStrategy()
        assert mp.get_words() == []
