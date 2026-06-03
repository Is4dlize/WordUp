# 📚 WordUp — Aprende inglés con tarjetas

WordUp es una aplicación web para aprender vocabulario en inglés mediante flashcards. El sistema incluye tres bibliotecas de vocabulario curadas por nivel (básico, intermedio y avanzado) y una biblioteca personal donde el usuario agrega sus propias palabras. Cada palabra lleva seguimiento de aciertos, errores y porcentaje de dominio, y el quiz prioriza automáticamente las palabras más difíciles.

---

## 🎯 Objetivo

Permitir a cualquier persona que aprende inglés practicar vocabulario de forma sistemática, con seguimiento real del progreso y la posibilidad de construir su propio banco de palabras personalizado.

---

## ✨ Funcionalidades principales

- **4 bibliotecas de vocabulario**: Básico (A1-A2), Intermedio (B1-B2), Avanzado (C1-C2) y Mis palabras
- **Quiz de flashcards** con animación flip 3D, navegación por teclado y priorización inteligente por dominio
- **CRUD completo** de la biblioteca personal con búsqueda y filtros
- **Panel de estadísticas** global con ranking de palabras más falladas y dominadas
- **Historial de sesiones** por biblioteca y global
- **Exportación de progreso** completo en formato JSON
- **Hilo en segundo plano** que recalcula estadísticas cada 60 segundos sin interrumpir la sesión

---

## 🛠️ Tecnologías utilizadas

| Componente | Tecnología |
|---|---|
| Backend | Python 3.12 · Flask 3.0 |
| Base de datos | SQLite · SQLAlchemy 3.1 |
| Frontend | HTML5 · CSS3 · JavaScript ES6 · Jinja2 |
| Concurrencia | threading.Thread (daemon) |
| Serialización | JSON · CSV |
| Pruebas | pytest 8.3 |

---

## 🚀 Instalación

**Requisitos:** Python 3.10 o superior

```bash
# 1. Clonar el repositorio
git clone <URL_DEL_REPOSITORIO>
cd wordup

# 2. Crear entorno virtual
python -m venv venv

# 3. Activar el entorno virtual
# Windows:
venv\Scripts\activate
# macOS / Linux:
source venv/bin/activate

# 4. Instalar dependencias
pip install -r requirements.txt
```

---

## ▶️ Ejecución

```bash
python main.py
```

Abrir en el navegador: [http://localhost:5000](http://localhost:5000)

Al iniciar por primera vez, el sistema crea automáticamente la base de datos SQLite y carga las tres bibliotecas predefinidas desde los archivos CSV en `data/csv/`.

---

## 🧪 Pruebas

```bash
python -m pytest tests/ -v
```

---

## 📁 Estructura del repositorio

```
wordup/
├── app/
│   ├── business_logic/      # Lógica del quiz: Strategy, FlashcardService
│   ├── infrastructure/      # CsvLoader, ConfigManager, StatsWorker
│   ├── persistence/         # Modelos SQLAlchemy, WordRepository
│   ├── routes/              # Blueprints Flask: main, words, quiz, stats
│   └── templates/           # Plantillas Jinja2
├── data/
│   ├── csv/                 # Vocabulario predefinido (basic, intermediate, advanced)
│   ├── config.json          # Configuración del usuario (generado)
│   └── stats.json           # Estadísticas en caché (generado)
├── static/
│   ├── css/                 # Estilos por módulo
│   └── js/                  # Lógica del quiz
├── tests/                   # Pruebas con pytest
├── main.py                  # Punto de entrada
└── requirements.txt
```

---

## 🎮 Uso

1. Abre [http://localhost:5000](http://localhost:5000)
2. Elige una biblioteca y haz clic en **Practicar**
3. Haz clic en la tarjeta (o presiona `Espacio`) para revelar el significado
4. Presiona `→` si la sabías o `←` si no la sabías
5. Al terminar, consulta tu progreso en **Estadísticas**
6. Agrega tus propias palabras desde **Mis palabras**

**Atajos de teclado durante el quiz:**

| Tecla | Acción |
|---|---|
| `Espacio` | Voltear tarjeta |
| `→` | La sabía (correcto) |
| `←` | No la sabía (incorrecto) |

---

## 🏗️ Arquitectura

El proyecto sigue una arquitectura en 4 capas:

- **Interfaz** — Blueprints Flask con rutas HTTP y plantillas Jinja2
- **Lógica de negocio** — `FlashcardService` con patrón Strategy para selección de biblioteca y patrón Repository para acceso a datos
- **Persistencia** — Modelos SQLAlchemy sobre SQLite, archivos CSV y JSON
- **Infraestructura** — `StatsWorker` (hilo daemon), `CsvLoader` y `ConfigManager`

---

## 🔮 Posibles mejoras futuras

- Soporte para múltiples usuarios con autenticación
- Algoritmo de repetición espaciada SM-2
- Soporte para otros pares de idiomas
- Generación automática de ejemplos de uso con IA
- Exportación del progreso en PDF

---

## 📄 Documentación académica

Ver `documentation/project_report.pdf` para el informe técnico completo con justificación de patrones de diseño, cumplimiento de temas del curso y uso de agentes de IA.

---

*Proyecto final — Programación Avanzada 2026*
*Universidad Distrital Francisco José de Caldas*
