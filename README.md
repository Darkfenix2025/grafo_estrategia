# JurisGraph — Grafo de Conocimiento Judicial

Sistema que analiza expedientes judiciales, detecta patrones cruzados entre casos y visualiza conexiones para diseñar estrategias legales.

---

## Qué hace

- **Ingesta** expedientes `.md` generados por el concateneitor, segmentando cada documento en sus movimientos individuales (oficios, cédulas, resoluciones, audiencias, escritos, pericias, etc.)
- **Embeddea** cada movimiento con `embeddinggemma:300m` vía Ollama y los indexa en ChromaDB para búsqueda semántica
- **Analiza** patrones cruzados entre expedientes del mismo cliente usando Gemini (estrategias, contradicciones, oportunidades, riesgos)
- **Visualiza** las relaciones en un grafo interactivo (Cytoscape.js) con nodos por cliente, expediente, entidad, hallazgo y presentación
- **Bitácora de hallazgos**: conocimiento acumulado del estudio, reutilizable entre expedientes y clientes
- **Chat** con `gemma4:12b` (local, sin costo) para redactar presentaciones judiciales con contexto del expediente

---

## Stack

| Capa | Tecnología |
|---|---|
| Backend API | Python 3.12+ / FastAPI |
| Embeddings | `embeddinggemma:300m` vía Ollama (local) |
| LLM análisis | Gemini API (`gemini-2.5-flash`) |
| LLM chat | `gemma4:12b` vía Ollama (local) |
| Vector DB | ChromaDB (local) |
| Grafo | NetworkX + export JSON |
| Frontend | React 19 + TypeScript + Vite |
| Visualización | Cytoscape.js |
| Persistencia | SQLite + ChromaDB |

---

## Requisitos previos

- Python 3.12+
- Node.js 18+
- [Ollama](https://ollama.com) corriendo localmente con los modelos:
  ```
  ollama pull embeddinggemma:300m
  ollama pull gemma4:12b
  ```
- API key de [Google Gemini](https://aistudio.google.com/app/apikey)

---

## Instalación

### 1. Clonar el repo

```bash
git clone https://github.com/Darkfenix2025/grafo_estrategia.git
cd grafo_estrategia
```

### 2. Configurar variables de entorno

```bash
cp .env.example .env
# Editar .env y completar GEMINI_API_KEY
```

### 3. Backend

```bash
cd backend
pip install -r requirements.txt
python -m uvicorn main:app --host 0.0.0.0 --port 8003 --reload
```

### 4. Frontend

```bash
cd frontend
npm install
npm run dev
```

La app queda disponible en `http://localhost:5173`.

---

## Estructura del proyecto

```
jurisgraph/
├── .env.example              # Variables de entorno (copiar como .env)
├── backend/
│   ├── main.py               # FastAPI app
│   ├── config.py             # Settings (lee .env)
│   ├── requirements.txt
│   ├── models/
│   │   ├── db.py             # SQLAlchemy models + init_db
│   │   └── schemas.py        # Pydantic schemas
│   ├── services/
│   │   ├── ingestion.py      # Parser de .md → movimientos
│   │   ├── embeddings.py     # ChromaDB + Ollama embeddings
│   │   ├── analyzer.py       # Análisis cruzado con Gemini
│   │   ├── graph.py          # Construcción del grafo (NetworkX)
│   │   ├── entity_extractor.py  # Extracción de personas, juzgados, artículos
│   │   ├── hallazgos.py      # CRUD bitácora de hallazgos
│   │   ├── presentaciones.py # CRUD presentaciones
│   │   └── chat.py           # Chat streaming con gemma4:12b
│   └── routers/
│       ├── cases.py
│       ├── clients.py
│       ├── analysis.py
│       ├── graph.py
│       ├── hallazgos.py
│       ├── presentaciones.py
│       └── chat.py
├── frontend/
│   ├── src/
│   │   ├── App.tsx
│   │   ├── api/client.ts     # Fetch wrapper con tipos
│   │   └── components/
│   │       ├── GraphView.tsx
│   │       ├── ClientPanel.tsx
│   │       ├── CaseDetail.tsx
│   │       ├── HallazgosBoard.tsx
│   │       ├── PatternCards.tsx
│   │       ├── SearchBar.tsx
│   │       ├── ChatWindow.tsx
│   │       └── IngestForm.tsx
│   └── package.json
├── data/                     # Generado en runtime (no versionado)
│   ├── jurisgraph.db
│   └── chroma/
└── concateneitor.py          # Script de concatenación de PDFs
```

---

## Uso

### Ingresar un expediente

1. Ir a la tab **Ingresar** en el frontend
2. Seleccionar el `.md` generado por el concateneitor
3. Ingresar el nombre del cliente (se crea automáticamente si no existe)
4. El sistema detecta automáticamente: número de expediente, tipo de caso, fuente (PJN/SCBA)

El ingreso segmenta el expediente por movimiento individual (cada PDF original es un chunk), genera embeddings y extrae entidades (personas, juzgados, artículos citados, montos).

### Análisis de patrones

Con 2 o más expedientes del mismo cliente, ir a **Patrones** → "Ejecutar análisis". Gemini detecta estrategias, contradicciones, oportunidades y riesgos cruzados.

### Búsqueda semántica

En la tab **Búsqueda**, escribir en lenguaje natural: *"resoluciones sobre alimentos provisorios"* o *"escritos donde se citó el artículo 80"*.

### Bitácora de hallazgos

En **Hallazgos** se registra el conocimiento acumulado del estudio: jurisprudencia útil, tácticas probadas, patrones de jueces. Cada hallazgo es reutilizable y se puede vincular a múltiples expedientes.

### Chat para redactar presentaciones

Desde el detalle de cualquier expediente, abrir el chat. El asistente (gemma4:12b, local) recibe automáticamente el resumen del caso y los hallazgos vinculados. Al terminar, se puede guardar el borrador como presentación.

---

## API

El backend expone los endpoints en `http://localhost:8003/api`. Documentación interactiva disponible en `http://localhost:8003/docs`.

Endpoints principales:

| Método | Ruta | Descripción |
|---|---|---|
| `POST` | `/api/cases/ingest` | Ingresar expediente (.md) |
| `GET` | `/api/cases/` | Listar expedientes |
| `GET` | `/api/clients/{id}/graph` | Grafo de un cliente |
| `GET` | `/api/analysis/{client_id}` | Análisis cruzado con Gemini |
| `POST` | `/api/analysis/search` | Búsqueda semántica |
| `GET/POST` | `/api/hallazgos/` | CRUD bitácora |
| `POST` | `/api/chat/sessions/{id}/messages` | Chat streaming (SSE) |

---

## Notas

- Los expedientes y la base de datos son locales y no se versionan (ver `.gitignore`)
- El chat y los embeddings corren 100% local vía Ollama — sin costo y sin enviar datos a terceros
- Solo el análisis cruzado usa Gemini API (consume tokens)
- El puerto por defecto del backend es `8003` para no colisionar con otros servicios locales
