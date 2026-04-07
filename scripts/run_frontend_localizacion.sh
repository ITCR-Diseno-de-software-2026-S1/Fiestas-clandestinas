#!/bin/bash
# Script: Inicia el bundle Frontend 2 - Localización de Fiestas
# Corre el servidor apuntando al frontend de localización en puerto 8002
set -e
cd "$(dirname "$0")/.."

echo "🗺️  Iniciando Frontend 2: Localización de Fiestas"
echo "──────────────────────────────────────────"
echo "   URL: http://127.0.0.1:8002/localizacion/"
echo "   (Buscar y localizar fiestas disponibles)"
echo "──────────────────────────────────────────"

DJANGO_FRONTEND=localizacion python manage.py runserver 8002
