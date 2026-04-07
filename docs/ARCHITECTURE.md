# Documentación de Arquitectura — Fiestas Clandestinas

## Topología: Monolito con SSR

### ¿Qué es un monolito Django?

Un monolito es una aplicación donde **todos los componentes se despliegan como una sola unidad**: un proceso, una base de datos, un servidor. Django es naturalmente monolítico: el ORM, el sistema de templates, el enrutador de URLs y el servidor WSGI son parte del mismo framework.

### Separación lógica de componentes

Aunque la aplicación es un monolito, internamente está organizada en capas bien definidas:

```
HTTP Request
     │
     ▼
┌──────────────────────────────────┐
│         URL Router               │  urls.py
│  /invitados/  /localizacion/     │
│  /api/fiestas  /server/          │
└──────────────┬───────────────────┘
               │
               ▼
┌──────────────────────────────────┐
│           Views Layer            │  views.py
│  InvitadosIndexView              │  — Recibe HTTP
│  LocalizacionIndexView           │  — Valida input básico
│  FiestasApiView                  │  — Llama al servicio
│  CrearFiestaView                 │  — Renderiza template
└──────────────┬───────────────────┘
               │ delega toda la lógica
               ▼
┌──────────────────────────────────┐
│         Service Layer            │  services/fiesta_service.py
│  FiestaService                   │  — Reglas de negocio
│  - listar_fiestas()              │  — Validaciones de dominio
│  - crear_fiesta()                │  — Orquesta repositorios
│  - registrar_invitado()          │  — Retorna ResultadoOperacion
└──────────────┬───────────────────┘
               │ usa repositorios
               ▼
┌──────────────────────────────────┐
│        Repository Layer          │  repositories/
│  FiestaRepository                │  — Encapsula ORM
│  InvitadoRepository              │  — Transacciones atómicas
│                                  │  — Queries reutilizables
└──────────────┬───────────────────┘
               │ accede a modelos
               ▼
┌──────────────────────────────────┐
│          Model Layer             │  models.py
│  Fiesta                          │  — Estructura de datos
│  Invitado                        │  — Propiedades computadas
│                                  │  — Validadores
└──────────────┬───────────────────┘
               │ ORM (Django)
               ▼
┌──────────────────────────────────┐
│        SQLite Database           │  db.sqlite3
│  tabla: fiestas                  │
│  tabla: invitados                │
└──────────────────────────────────┘
```

## Frontends como "bundles" lógicos

Los dos frontends son **rutas distintas dentro del mismo servidor**, no aplicaciones separadas. La separación es **lógica**, no física:

| Bundle | Prefijo URL | Puerto independiente | Template |
|--------|------------|---------------------|----------|
| Frontend Invitados | `/invitados/` | 8001 | `frontend_invitados.html` |
| Frontend Localización | `/localizacion/` | 8002 | `frontend_localizacion.html` |
| Servidor/Gestión | `/server/` | 8000 | `listar_fiestas.html` |
| API REST | `/api/` | 8000 | — (JSON) |

Los scripts `run_frontend_*.sh` lanzan instancias de `manage.py runserver` en puertos diferentes, simulando la ejecución independiente de cada bundle aunque compartan el mismo código base.

## Patrón PRG (Post-Redirect-Get)

Las operaciones de escritura desde formularios HTML siguen el patrón PRG:

```
Browser          Django Views         Service
   │                  │                  │
   │── POST /form ───►│                  │
   │                  │── crear_fiesta()►│
   │                  │◄─ resultado ─────│
   │◄─ 302 Redirect ──│  (si éxito)      │
   │── GET /lista ───►│                  │
   │◄─ 200 HTML ──────│                  │
```

Esto evita el reenvío accidental del formulario al refrescar la página.

## Reglas de negocio implementadas

| Regla | Implementación |
|-------|---------------|
| Fiesta debe tener nombre | `FiestaService.crear_fiesta()` |
| Capacidad mínima = 1 | `FiestaService.crear_fiesta()` |
| No registrar si fiesta está llena | `FiestaService.registrar_invitado()` |
| Marcar como llena automáticamente | `FiestaService.registrar_invitado()` |
| Invitado debe tener nombre | `FiestaService.registrar_invitado()` |
| Incremento atómico de invitados | `FiestaRepository.actualizar_invitados()` |

## Base de datos: SQLite

SQLite es el motor de base de datos local. Es ideal para desarrollo porque:
- No requiere servidor externo
- El archivo `db.sqlite3` es portable
- Django lo soporta nativamente sin configuración adicional

Para producción se podría migrar a PostgreSQL cambiando únicamente la sección `DATABASES` en `settings.py`.
