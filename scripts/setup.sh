#!/bin/bash
# Setup inicial completo del proyecto
set -e
cd "$(dirname "$0")/.."

echo "🎉 Setup: Fiestas Clandestinas"
echo "══════════════════════════════"

# Verificar Python
python --version

# Instalar dependencias
echo "📦 Instalando dependencias..."
pip install -r requirements.txt -q

# Migraciones
echo "🗄️  Aplicando migraciones..."
python manage.py migrate --run-syncdb

# Superusuario
python manage.py shell -c "
from django.contrib.auth import get_user_model
User = get_user_model()
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@local.dev', 'admin')
    print('  ✓ Superusuario: admin / admin')
else:
    print('  ✓ Superusuario ya existe')
"

# Datos de ejemplo
python manage.py loaddata fiestas/fixtures/initial_data.json 2>/dev/null || \
python manage.py shell -c "
from fiestas.models import Fiesta
from django.utils import timezone
from datetime import timedelta
if Fiesta.objects.count() == 0:
    Fiesta.objects.create(nombre='La Finca del Terror', descripcion='Rumba con piscina y zona de camping.', direccion='Km 5, Carretera a Santa Ana', ciudad='San José', tipo_lugar='finca', capacidad_maxima=50, fecha_evento=timezone.now() + timedelta(days=7))
    Fiesta.objects.create(nombre='Rooftop Clandestino', descripcion='Vista al volcán, buena vibra.', direccion='Calle 42, Edif. Mirador, Piso 12', ciudad='Cartago', tipo_lugar='apartamento', capacidad_maxima=25, fecha_evento=timezone.now() + timedelta(days=3))
    Fiesta.objects.create(nombre='Casa de la Playa', descripcion='A 100m del mar, fogata incluida.', direccion='Playa Hermosa, frente al kiosco azul', ciudad='Guanacaste', tipo_lugar='casa', capacidad_maxima=40, fecha_evento=timezone.now() + timedelta(days=14))
    print('  ✓ 3 fiestas de ejemplo cargadas')
else:
    print(f'  ✓ {Fiesta.objects.count()} fiestas ya existentes')
"

echo ""
echo "══════════════════════════════"
echo "✅ Setup completo. Ejecutar:"
echo "   bash scripts/run_server.sh"
echo "══════════════════════════════"
