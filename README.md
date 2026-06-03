# 📚 WordUp — Aprende inglés con tarjetas

> Aplicación web de flashcards para aprender vocabulario en inglés de forma personalizada e inteligente.

---

## 📌 Descripción del problema que resuelve

Aprender vocabulario en un idioma extranjero es una de las tareas más repetitivas y difíciles del proceso de aprendizaje. La mayoría de las personas que estudian inglés por su cuenta no cuentan con una herramienta personalizada que les permita:

- Practicar vocabulario según su nivel real
- Registrar las palabras que encuentran en su día a día
- Ver su progreso de forma clara y motivadora

Las aplicaciones existentes ofrecen vocabulario predefinido sin posibilidad de personalización. **WordUp** resuelve esto combinando tres bibliotecas de vocabulario curadas por nivel con una biblioteca personal donde cada usuario agrega sus propias palabras, convirtiéndolas en flashcards interactivas con seguimiento de progreso.

---

## 🎯 Objetivo general de la solución

Desarrollar una aplicación web en Python con Flask que permita a cualquier persona que aprende inglés seleccionar su nivel, practicar vocabulario mediante flashcards inteligentes, gestionar su propia biblioteca de palabras y visualizar su progreso de forma independiente por cada biblioteca.

---

## ✨ Funcionalidades principales

- **4 bibliotecas de vocabulario independientes**
  - Básico (A1-A2): 50 palabras esenciales del día a día
  - Intermedio (B1-B2): 51 palabras para ampliar el vocabulario
  - Avanzado (C1-C2): 50 palabras para dominar el idioma
  - Mis palabras: biblioteca personal con CRUD completo

- **Quiz de flashcards inteligente**
  - Animación flip 3D al revelar el significado
  - Navegación por teclado (`Espacio`, `←`, `→`)
  - Priorización automática de palabras con menor dominio
  - Resumen detallado al finalizar cada sesión

- **Gestión de palabras personales (CRUD)**
  - Agregar palabras con traducción y categoría
  - Editar y eliminar con confirmación
  - Búsqueda en tiempo real por inglés o español

- **Panel de estadísticas global**
  - Dominio ponderado por biblioteca
  - Top 10 palabras más falladas y más dominadas
  - Historial completo de sesiones con resultado visual

- **Exportación de progreso**
  - Descarga del progreso completo en formato JSON

- **Estadísticas en segundo plano**
  - Hilo daemon que recalcula dominio cada 60 segundos

---

## 🛠️ Tecnologías utilizadas

| Componente | Tecnología |
|---|---|
| Lenguaje | Python 3.10+ |
| Backend | Flask 3.0 |
| Base de datos | SQLite + SQLAlchemy 3.1 |
| Frontend | HTML5, CSS3, JavaScript ES6, Jinja2 |
| Concurrencia | `threading.Thread` (daemon) |
| Serialización | JSON, CSV |
| Pruebas | pytest 8.3 |
| Control de versiones | Git + GitHub |

---

## ⚙️ Instrucciones de instalación

**Requisitos previos:** Python 3.10 o superior instalado en el sistema.

```bash
# 1. Clonar el repositorio
git clone https://github.com/Is4dlize/WordUp.git
cd WordUp

# 2. Crear el entorno virtual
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

## ▶️ Instrucciones de ejecución

```bash
# Con el entorno virtual activo
python main.py
```

Abrir en el navegador: **http://localhost:5000**

Al iniciar por primera vez, el sistema:
1. Crea automáticamente la base de datos `wordup.db`
2. Carga las tres bibliotecas predefinidas desde los archivos CSV en `data/csv/`
3. Crea la biblioteca personal vacía "Mis palabras"
4. Arranca el hilo de estadísticas en segundo plano

Para ejecutar las pruebas:

```bash
python -m pytest tests/ -v
```

---

## 📁 Estructura general del repositorio

```
wordup/
├── app/
│   ├── business_logic/
│   │   ├── flashcard_service.py   # Lógica del quiz con patrón Strategy
│   │   └── strategies.py          # 4 estrategias de biblioteca
│   ├── infrastructure/
│   │   ├── config_manager.py      # Serialización JSON
│   │   ├── csv_loader.py          # Carga inicial desde CSV
│   │   └── stats_worker.py        # Hilo daemon de estadísticas
│   ├── persistence/
│   │   ├── models.py              # Modelos SQLAlchemy: Library, Word, QuizSession
│   │   └── word_repository.py     # Patrón Repository
│   ├── routes/
│   │   ├── main.py                # Rutas: inicio, detalle, exportar
│   │   ├── quiz.py                # Rutas: quiz completo
│   │   ├── stats.py               # Rutas: panel de estadísticas
│   │   └── words.py               # Rutas: CRUD palabras personales
│   └── templates/
│       ├── errors/                # 404 y 500
│       ├── quiz/                  # quiz.html y summary.html
│       ├── stats/                 # stats.html
│       ├── words/                 # list, form, confirm_delete
│       ├── index.html             # Pantalla de inicio
│       ├── layout.html            # Plantilla base con herencia
│       └── library.html           # Detalle de biblioteca
├── data/
│   └── csv/
│       ├── basic.csv              # Vocabulario básico A1-A2
│       ├── intermediate.csv       # Vocabulario intermedio B1-B2
│       └── advanced.csv           # Vocabulario avanzado C1-C2
├── documentation/
│   └── project_report.pdf         # Informe académico técnico
├── static/
│   ├── css/
│   │   ├── main.css               # Estilos globales
│   │   ├── quiz.css               # Estilos y animaciones del quiz
│   │   ├── words.css              # Estilos del CRUD
│   │   ├── library.css            # Estilos de detalle de biblioteca
│   │   └── stats.css              # Estilos del panel de estadísticas
│   └── js/
│       └── quiz.js                # Lógica de teclado y animaciones
├── tests/
│   └── test_app.py                # 17 pruebas con pytest
├── .gitignore
├── main.py                        # Punto de entrada
├── README.md
└── requirements.txt
```

---

## 🖼️ Ejemplos de uso y capturas

### Pantalla de inicio — selección de biblioteca

<!-- CAPTURA 1: Toma una captura de http://localhost:5000 mostrando las 4 tarjetas de biblioteca -->
<!-- Guarda la imagen en documentation/ y reemplaza la línea de abajo -->
> 📷 *Captura pendiente — pantalla de inicio con las 4 bibliotecas*

---

### Quiz de flashcards — frente de la tarjeta

<!-- CAPTURA 2: Toma una captura del quiz con la tarjeta en el frente (palabra en inglés visible) -->
> 📷 *Captura pendiente — tarjeta mostrando la palabra en inglés*

---

### Quiz de flashcards — reverso de la tarjeta

<!-- CAPTURA 3: Toma una captura del quiz con la tarjeta volteada (significado visible) y los botones de respuesta -->
> 📷 *Captura pendiente — tarjeta volteada con significado y botones de respuesta*

---

### Resumen de sesión

<!-- CAPTURA 4: Toma una captura de la pantalla de resumen después de completar un quiz -->
> 📷 *Captura pendiente — resumen al finalizar el quiz con porcentaje de aciertos*

---

### Gestión de palabras personales

<!-- CAPTURA 5: Toma una captura de /words/ con algunas palabras agregadas -->
> 📷 *Captura pendiente — lista de palabras personales con barras de dominio*

---

### Panel de estadísticas

<!-- CAPTURA 6: Toma una captura de /stats/ después de haber practicado varias sesiones -->
> 📷 *Captura pendiente — panel de estadísticas con dominio por biblioteca e historial*

---

### Detalle de biblioteca

<!-- CAPTURA 7: Toma una captura de /library/1 mostrando las palabras y el historial -->
> 📷 *Captura pendiente — página de detalle de la biblioteca Básico*

---

### Atajos de teclado durante el quiz

| Tecla | Acción |
|---|---|
| `Espacio` | Voltear tarjeta para ver el significado |
| `→` | Marcar como correcta (la sabía) |
| `←` | Marcar como incorrecta (no la sabía) |

---

## 📊 Estado actual del proyecto

El proyecto está **completamente funcional** con todas las características implementadas:

- ✅ 4 bibliotecas de vocabulario (3 predefinidas + 1 personal)
- ✅ Quiz de flashcards con animaciones y navegación por teclado
- ✅ CRUD completo de palabras personales con búsqueda
- ✅ Seguimiento de dominio por palabra y por biblioteca
- ✅ Panel de estadísticas global con historial de sesiones
- ✅ Hilo de concurrencia para recálculo de estadísticas
- ✅ Exportación de progreso en JSON
- ✅ 17 pruebas automatizadas con pytest
- ✅ Páginas de error 404 y 500

---

## 🔮 Posibles mejoras futuras

- **Múltiples usuarios** con sistema de autenticación (registro e inicio de sesión)
- **Algoritmo SM-2** de repetición espaciada para optimizar los intervalos de repaso
- **Soporte multiidioma** para otros pares de idiomas además de inglés-español
- **Generación de ejemplos** de uso mediante integración con una API de IA
- **Exportación en PDF** del progreso y reporte de aprendizaje
- **Modo oscuro** con detección automática de preferencia del sistema
- **Importación de palabras** desde archivos CSV propios del usuario

---

## 📄 Documentación académica

El informe técnico completo, incluyendo justificación de patrones de diseño, cumplimiento de temas del curso y uso de agentes de IA, se encuentra en:

```
documentation/project_report.pdf
```

---

*Proyecto final — Programación Avanzada 2026*
*Universidad Distrital Francisco José de Caldas*
*Ing. Jonathan Roberto Torres Castillo, PhD.*
