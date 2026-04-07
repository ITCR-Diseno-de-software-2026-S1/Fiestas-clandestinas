"""
URL Configuration del app fiestas.
Organizado por "bundles" lógicos correspondientes a cada frontend.
"""
from django.urls import path
from fiestas import views

# ── Frontend 1: Invitados ───────────────────
invitados_urlpatterns = [
    path("", views.InvitadosIndexView.as_view(), name="index"),
    path("<int:fiesta_id>/invitados/", views.InvitadosFiestaDetalleView.as_view(), name="detalle"),
]

# ── Frontend 2: Localización ────────────────
localizacion_urlpatterns = [
    path("", views.LocalizacionIndexView.as_view(), name="index"),
]

# ── API REST ────────────────────────────────
api_urlpatterns = [
    path("fiestas", views.FiestasApiView.as_view(), name="fiestas_api"),
]

# ── Server (Admin / Gestión) ────────────────
server_urlpatterns = [
    path("", views.ListarFiestasView.as_view(), name="listar"),
    path("crear/", views.CrearFiestaView.as_view(), name="crear"),
]
