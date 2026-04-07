# Agentes de IA — Definición y Uso

## Agente principal: Claude (Anthropic)

Este proyecto fue construido íntegramente con **Claude Sonnet** como agente especializado en coding dentro de la plataforma Claude.ai.

## Capacidades del agente utilizadas

### 1. Diseño arquitectónico
El agente propuso y justificó la arquitectura de capas (Model → Repository → Service → View) adecuada para un monolito Django con SSR, explicando el trade-off frente a microservicios.

### 2. Generación de código
- Modelos Django con validadores y propiedades computadas
- Repositorios con transacciones atómicas y queries con `Q()` y `F()`
- Servicio de negocio con DTO `ResultadoOperacion`
- Vistas basadas en clases (CBV) con `method_decorator`
- Templates HTML con CSS moderno (variables CSS, gradientes, animaciones)
- Scripts Bash para ejecución independiente de bundles

### 3. Validación de patrones
- Patrón PRG (Post-Redirect-Get) en formularios
- Repository Pattern sobre Django ORM
- Separación de concerns entre capas
- `csrf_exempt` solo en el endpoint API

### 4. Documentación técnica
- README con diagramas ASCII de arquitectura
- Documentación de API con ejemplos `curl`
- Explicación del paradigma monolítico vs microservicios

## Instrucciones al agente (prompts)

### Prompt inicial
```
Construir una aplicación Django monolítica con SSR para gestión de fiestas 
clandestinas. Arquitectura en capas: Model, Repository, Service. 
Dos frontends separados lógicamente. API REST GET/POST /fiestas. SQLite local.
```

### Prompt de continuación
```
Continuar — completar scripts, fixtures, documentación, y verificación 
de funcionamiento completo del sistema.
```

## Herramientas del agente

| Herramienta | Uso |
|-------------|-----|
| `bash_tool` | Ejecutar comandos Django, verificar migraciones, correr tests |
| `create_file` | Generar archivos de código |
| `str_replace` | Corregir y refinar código existente |
| `view` | Inspeccionar estructura de archivos y skills |

## Verificación automática

El agente ejecutó verificaciones en cada paso:
```bash
python manage.py check      # 0 errores del sistema
python manage.py migrate    # Migraciones aplicadas correctamente
python -c "..."             # Tests de capas end-to-end
```
