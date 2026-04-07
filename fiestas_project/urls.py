"""
URL Configuration principal del monolito.
Cada bundle se monta en su propio prefijo de URL.
"""
from django.contrib import admin
from django.urls import path, include
from django.http import HttpResponseRedirect
from fiestas.urls import (
    invitados_urlpatterns,
    localizacion_urlpatterns,
    api_urlpatterns,
    server_urlpatterns,
)

urlpatterns = [
    # Redirect raíz al servidor de gestión
    path("", lambda r: HttpResponseRedirect("/server/")),

    # ── Bundles / Frontends ─────────────────────────
    path("invitados/", include((invitados_urlpatterns, "invitados"))),
    path("localizacion/", include((localizacion_urlpatterns, "localizacion"))),
    path("server/", include((server_urlpatterns, "server"))),

    # ── API REST ────────────────────────────────────
    path("api/", include((api_urlpatterns, "api"))),

    # ── Admin Django ────────────────────────────────
    path("admin/", admin.site.urls),
]
