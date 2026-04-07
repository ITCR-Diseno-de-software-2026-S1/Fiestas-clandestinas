# 🎉 Fiestas Clandestinas — Monolito Django

Aplicación web monolítica con Server Side Rendering (SSR) para la gestión de fiestas en casas y fincas. Construida con Django, arquitectura en capas y múltiples frontends lógicamente separados dentro del mismo monorepo.

---

## 📐 Arquitectura

```
┌─────────────────────────────────────────────────────────┐
│                    MONOLITO DJANGO                       │
│                                                         │
│  ┌──────────────┐  ┌─────────────────┐  ┌───────────┐  │
│  │  Frontend 1  │  │   Frontend 2    │  │  API REST  │  │
│  │  Invitados   │  │  Localización  │  │  /api/     │  │
│  │  /invitados/ │  │  /localizacion/ │  │            │  │
│  └──────┬───────┘  └───────┬─────────┘  └─────┬─────┘  │
│         └──────────────────┴──────────────────┘         │
│                            │                            │
│              ┌─────────────▼──────────────┐             │
│              │        VIEWS (Django)       │             │
│              └─────────────┬──────────────┘             │
│                            │ delega a                   │
│              ┌─────────────▼──────────────┐             │
│              │   SERVICE LAYER (negocio)   │             │
│              │   FiestaService             │             │
│              └─────────────┬──────────────┘             │
│                            │ usa                        │
│              ┌─────────────▼──────────────┐             │
│              │  REPOSITORY LAYER (datos)   │             │
│              │  FiestaRepository           │             │
│              │  InvitadoRepository         │             │
│              └─────────────┬──────────────┘             │
│                            │ ORM                        │
│              ┌─────────────▼──────────────┐             │
│              │     MODEL LAYER             │             │
│              │     Fiesta, Invitado        │             │
│              └─────────────┬──────────────┘             │
│                            │                            │
│              ┌─────────────▼──────────────┐             │
│              │      SQLite (local)         │             │
│              └────────────────────────────┘             │
└─────────────────────────────────────────────────────────┘
```

### Capas de la arquitectura

| Capa | Módulo | Responsabilidad |
|------|--------|-----------------|
| **Model** | `fiestas/models.py` | Estructura de datos, validadores, propiedades de dominio |
| **Repository** | `fiestas/repositories/` | Acceso al ORM, queries, transacciones atómicas |
| **Service** | `fiestas/services/` | Reglas de negocio, validaciones, orquestación |
| **Views** | `fiestas/views.py` | HTTP, renderizado SSR, delegación al servicio |
| **Templates** | `fiestas/templates/` | HTML renderizado en servidor |

---

## 🗂️ Estructura del Proyecto

```
fiestas_project/
├── fiestas/                        # App principal Django
│   ├── models.py                   # Capa: Modelo (Fiesta, Invitado)
│   ├── views.py                    # Controladores HTTP (SSR)
│   ├── urls.py                     # Rutas separadas por bundle
│   ├── admin.py                    # Panel de administración
│   ├── apps.py                     # Configuración del app
│   ├── repositories/               # Capa: Repositorio
│   │   ├── fiesta_repository.py
│   │   └── invitado_repository.py
│   ├── services/                   # Capa: Lógica de Negocio
│   │   └── fiesta_service.py
│   ├── templates/fiestas/          # Templates HTML (SSR)
│   │   ├── base.html
│   │   ├── frontend_invitados.html     # Frontend 1
│   │   ├── frontend_localizacion.html  # Frontend 2
│   │   ├── listar_fiestas.html
│   │   ├── crear_fiesta.html
│   │   └── detalle_invitados.html
│   ├── fixtures/
│   │   └── initial_data.json       # Datos de ejemplo
│   └── migrations/
├── fiestas_project/                # Configuración Django
│   ├── settings.py
│   ├── urls.py                     # URL root con prefijos por bundle
│   └── wsgi.py
├── scripts/                        # Ejecución independiente por bundle
│   ├── run_server.sh               # Servidor principal (puerto 8000)
│   ├── run_frontend_invitados.sh   # Frontend Invitados (puerto 8001)
│   └── run_frontend_localizacion.sh# Frontend Localización (puerto 8002)
├── static/                         # Archivos estáticos
├── manage.py
├── requirements.txt
└── README.md
```

---

## 🚀 Instalación y ejecución

### Requisitos

- Python 3.10+
- pip

### 1. Clonar e instalar

```bash
git clone <repo-url>
cd fiestas_project

# Crear entorno virtual
python -m venv .venv
source .venv/bin/activate        # Linux/Mac
# .venv\Scripts\activate         # Windows

pip install -r requirements.txt
```

### 2. Ejecutar el servidor principal

```bash
bash scripts/run_server.sh
```

Esto realiza automáticamente:
- Migraciones de base de datos (SQLite)
- Creación del superusuario `admin/admin`
- Carga de 3 fiestas de ejemplo
- Inicio del servidor en `http://127.0.0.1:8000`

### 3. Ejecutar cada frontend de forma independiente

```bash
# Terminal 1 — Servidor principal
bash scripts/run_server.sh

# Terminal 2 — Frontend Invitados (puerto 8001)
bash scripts/run_frontend_invitados.sh

# Terminal 3 — Frontend Localización (puerto 8002)
bash scripts/run_frontend_localizacion.sh
```

---

## 🌐 URLs disponibles

| Bundle | URL | Descripción |
|--------|-----|-------------|
| Servidor principal | `http://127.0.0.1:8000/server/` | Gestión y listado de fiestas |
| Frontend Invitados | `http://127.0.0.1:8000/invitados/` | Registrar invitados |
| Frontend Localización | `http://127.0.0.1:8000/localizacion/` | Buscar y localizar fiestas |
| API REST | `http://127.0.0.1:8000/api/fiestas` | Endpoint JSON |
| Admin Django | `http://127.0.0.1:8000/admin/` | Panel de administración |

---

## 📡 API REST

### `GET /api/fiestas`

Lista todas las fiestas activas.

```bash
curl http://127.0.0.1:8000/api/fiestas
```

**Respuesta:**
```json
{
  "fiestas": [
    {
      "id": 1,
      "nombre": "La Finca del Terror",
      "direccion": "Km 5, Carretera a Santa Ana",
      "ciudad": "San José",
      "tipo_lugar": "finca",
      "capacidad_maxima": 50,
      "invitados_confirmados": 0,
      "cupos_disponibles": 50,
      "porcentaje_ocupacion": 0,
      "estado": "activa",
      "fecha_evento": "2025-05-01T20:00:00"
    }
  ],
  "total": 1
}
```

### `POST /api/fiestas`

Crea una nueva fiesta.

```bash
curl -X POST http://127.0.0.1:8000/api/fiestas \
  -H "Content-Type: application/json" \
  -d '{
    "nombre": "Fiesta en la Finca",
    "descripcion": "Gran rumba con piscina",
    "direccion": "Km 3, Ruta 27",
    "ciudad": "San José",
    "tipo_lugar": "finca",
    "capacidad_maxima": 80,
    "fecha_evento": "2025-06-15T20:00:00"
  }'
```

**Respuesta exitosa (201):**
```json
{
  "mensaje": "Fiesta 'Fiesta en la Finca' creada exitosamente.",
  "fiesta": {
    "id": 4,
    "nombre": "Fiesta en la Finca",
    "ciudad": "San José",
    "capacidad_maxima": 80,
    "estado": "activa"
  }
}
```

**Respuesta con error (400):**
```json
{
  "error": "El nombre de la fiesta es obligatorio."
}
```

---

## 🧠 Paradigma y decisiones de diseño

### ¿Por qué monolito?

El monolito Django permite compartir modelos, templates, y lógica de negocio sin necesidad de APIs entre servicios. Para una aplicación de este tamaño, es la topología más eficiente: **un solo proceso, una sola base de datos, sin latencia de red interna**.

### Separación lógica sin separación física

Los "frontends" son rutas distintas dentro del mismo servidor Django (`/invitados/`, `/localizacion/`). Esto permite:
- Mantener todo bajo el mismo proceso (monolito real)
- Ejecutar cada bundle en un puerto distinto cuando se necesita aislamiento
- Escalar horizontalmente si fuera necesario (cada script = instancia dedicada)

### ¿Por qué Repository Pattern en Django?

Django ORM ya es una abstracción, pero el Repository Pattern añade:
1. **Testabilidad**: se puede mockear el repositorio sin tocar la BD
2. **Separación de concerns**: las vistas/servicios no conocen el ORM
3. **Centralización de queries**: un solo lugar donde cambiar si se migra de SQLite a PostgreSQL

### Server Side Rendering (SSR)

Django renderiza el HTML completo en el servidor usando el sistema de templates. No hay JavaScript frameworks del lado del cliente. Las interacciones usan formularios HTML estándar con `POST` y redirecciones, siguiendo el patrón **PRG (Post-Redirect-Get)** para evitar reenvíos de formulario.

---

## 🤖 Agentes de IA utilizados

Este proyecto fue generado con la asistencia de **Claude (Anthropic)** como agente especializado en coding. El proceso incluyó:

1. **Diseño de arquitectura**: definición de capas (Model → Repository → Service → View)
2. **Generación de código**: todos los archivos Python, HTML y scripts de shell
3. **Validación de patrones**: revisión de PRG, transacciones atómicas, separación de concerns
4. **Documentación**: este README fue generado íntegramente por el agente

### Prompts utilizados

Ver el historial de conversación con Claude en el repositorio para el trazado completo de decisiones de implementación.

---

## 🧪 Verificación rápida

```bash
# Verificar que el sistema Django no tiene errores
python manage.py check

# Probar la API desde línea de comandos
curl http://127.0.0.1:8000/api/fiestas | python -m json.tool

# Acceder al shell de Django para inspeccionar datos
python manage.py shell -c "from fiestas.models import Fiesta; print(Fiesta.objects.all())"
```
