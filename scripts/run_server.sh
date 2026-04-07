#!/bin/bash
# Script: Inicia el servidor Django (bundle principal)
# Incluye migraciones y carga de datos de ejemplo
set -e
cd "$(dirname "$0")/.."

echo "🚀 Iniciando servidor Django..."
echo "──────────────────────────────────────────"

# Migraciones
echo "📦 Aplicando migraciones..."
python manage.py migrate --run-syncdb

# Superusuario automático
echo "👤 Creando superusuario (admin/admin)..."
python manage.py shell -c "
from django.contrib.auth import get_user_model
User = get_user_model()
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@clandestino.local', 'admin')
    print('  Superusuario creado: admin / admin')
else:
    print('  Superusuario ya existe.')
"

# Datos de ejemplo
python manage.py shell -c "
from fiestas.models import Fiesta
from django.utils import timezone
from datetime import timedelta

if Fiesta.objects.count() == 0:
    print('  Insertando datos de ejemplo...')
    Fiesta.objects.create(
        nombre='La Finca del Terror',
        descripcion='Rumba en finca con piscina y zona de camping.',
        direccion='Km 5, Carretera a Santa Ana',
        ciudad='San José',
        tipo_lugar='finca',
        capacidad_maxima=50,
        fecha_evento=timezone.now() + timedelta(days=7),
    )
    Fiesta.objects.create(
        nombre='Rooftop Clandestino',
        descripcion='Vista al volcán, buena vibra y mejor música.',
        direccion='Calle 42, Edif. Mirador, Piso 12',
        ciudad='Cartago',
        tipo_lugar='apartamento',
        capacidad_maxima=25,
        fecha_evento=timezone.now() + timedelta(days=3),
    )
    Fiesta.objects.create(
        nombre='Casa de la Playa',
        descripcion='A 100m del mar, fogata y música acústica.',
        direccion='Playa Hermosa, frente al kiosco azul',
        ciudad='Guanacaste',
        tipo_lugar='casa',
        capacidad_maxima=40,
        fecha_evento=timezone.now() + timedelta(days=14),
    )
    print('  3 fiestas de ejemplo creadas.')
else:
    print(f'  Ya existen {Fiesta.objects.count()} fiestas.')
"

echo ""
echo "──────────────────────────────────────────"
echo "✅ Servidor disponible en: http://127.0.0.1:8000"
echo "   Admin:        http://127.0.0.1:8000/admin/  (admin/admin)"
echo "   Gestión:      http://127.0.0.1:8000/server/"
echo "   API GET:      http://127.0.0.1:8000/api/fiestas"
echo "   API POST:     curl -X POST http://127.0.0.1:8000/api/fiestas ..."
echo "──────────────────────────────────────────"
python manage.py runserver
