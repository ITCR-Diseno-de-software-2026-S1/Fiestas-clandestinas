#!/bin/bash
# Script: Inicia el bundle Frontend 1 - Portal de Invitados
# Corre el servidor apuntando al frontend de invitados en puerto 8001
set -e
cd "$(dirname "$0")/.."

echo "🎟️  Iniciando Frontend 1: Portal de Invitados"
echo "──────────────────────────────────────────"
echo "   URL: http://127.0.0.1:8001/invitados/"
echo "   (Registrar invitados en fiestas activas)"
echo "──────────────────────────────────────────"

DJANGO_FRONTEND=invitados python manage.py runserver 8001
