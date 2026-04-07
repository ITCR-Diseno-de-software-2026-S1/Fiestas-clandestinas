"""
Views Layer - Controladores HTTP del monolito Django.
Cada vista delega la lógica al servicio correspondiente (nunca al repo directamente).
Renderiza templates HTML (Server Side Rendering).
"""
import json
from django.shortcuts import render, redirect, get_object_or_404
from django.views import View
from django.http import JsonResponse, HttpRequest
from django.contrib import messages
from django.views.decorators.http import require_http_methods
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt

from fiestas.services.fiesta_service import FiestaService

service = FiestaService()


# ─────────────────────────────────────────────
# FRONTEND 1: Gestión de Invitados
# ─────────────────────────────────────────────

class InvitadosIndexView(View):
    """Vista principal del Frontend de Invitados."""
    template_name = "fiestas/frontend_invitados.html"

    def get(self, request: HttpRequest):
        fiestas = service.listar_fiestas(solo_disponibles=False)
        context = {
            "fiestas": fiestas,
            "frontend": "invitados",
            "titulo": "Portal de Invitados",
        }
        return render(request, self.template_name, context)

    def post(self, request: HttpRequest):
        """POST para registrar un invitado en una fiesta."""
        fiesta_id = request.POST.get("fiesta_id")
        nombre = request.POST.get("nombre", "")
        telefono = request.POST.get("telefono", "")

        if not fiesta_id:
            messages.error(request, "Debes seleccionar una fiesta.")
            return redirect("invitados:index")

        resultado = service.registrar_invitado(int(fiesta_id), nombre, telefono)

        if resultado.exito:
            messages.success(request, resultado.mensaje)
        else:
            messages.error(request, resultado.mensaje)

        return redirect("invitados:index")


class InvitadosFiestaDetalleView(View):
    """Detalle de una fiesta con lista de invitados."""
    template_name = "fiestas/detalle_invitados.html"

    def get(self, request: HttpRequest, fiesta_id: int):
        fiesta = get_object_or_404(service.obtener_fiesta.__func__(service, fiesta_id).__class__,
                                   pk=fiesta_id) if False else service.obtener_fiesta(fiesta_id)
        if not fiesta:
            messages.error(request, "Fiesta no encontrada.")
            return redirect("invitados:index")

        invitados = service.obtener_invitados(fiesta_id)
        context = {
            "fiesta": fiesta,
            "invitados": invitados,
            "frontend": "invitados",
        }
        return render(request, self.template_name, context)


# ─────────────────────────────────────────────
# FRONTEND 2: Localización de Fiestas
# ─────────────────────────────────────────────

class LocalizacionIndexView(View):
    """Vista principal del Frontend de Localización."""
    template_name = "fiestas/frontend_localizacion.html"

    def get(self, request: HttpRequest):
        busqueda = request.GET.get("q", "")
        ciudad = request.GET.get("ciudad", "")
        solo_disponibles = request.GET.get("disponibles", "") == "1"

        fiestas = service.listar_fiestas(
            solo_disponibles=solo_disponibles,
            ciudad=ciudad,
            busqueda=busqueda,
        )

        context = {
            "fiestas": fiestas,
            "busqueda": busqueda,
            "ciudad": ciudad,
            "solo_disponibles": solo_disponibles,
            "frontend": "localizacion",
            "titulo": "Localizar Fiestas",
        }
        return render(request, self.template_name, context)


# ─────────────────────────────────────────────
# API REST: POST /fiestas  y  GET /fiestas
# ─────────────────────────────────────────────

@method_decorator(csrf_exempt, name="dispatch")
class FiestasApiView(View):
    """
    Endpoint REST principal:
      GET  /fiestas  → lista fiestas (JSON)
      POST /fiestas  → crea una fiesta (JSON)
    """

    def get(self, request: HttpRequest):
        """GET /fiestas - Listar fiestas disponibles."""
        fiestas = service.listar_fiestas()
        data = [
            {
                "id": f.pk,
                "nombre": f.nombre,
                "descripcion": f.descripcion,
                "direccion": f.direccion,
                "ciudad": f.ciudad,
                "tipo_lugar": f.tipo_lugar,
                "capacidad_maxima": f.capacidad_maxima,
                "invitados_confirmados": f.invitados_confirmados,
                "cupos_disponibles": f.cupos_disponibles,
                "porcentaje_ocupacion": f.porcentaje_ocupacion,
                "estado": f.estado,
                "fecha_evento": f.fecha_evento.isoformat(),
            }
            for f in fiestas
        ]
        return JsonResponse({"fiestas": data, "total": len(data)})

    def post(self, request: HttpRequest):
        """POST /fiestas - Crear una nueva fiesta."""
        try:
            if request.content_type and "application/json" in request.content_type:
                datos = json.loads(request.body)
            else:
                datos = request.POST.dict()
        except json.JSONDecodeError:
            return JsonResponse({"error": "JSON inválido."}, status=400)

        resultado = service.crear_fiesta(datos)

        if resultado.exito:
            fiesta = resultado.datos
            return JsonResponse(
                {
                    "mensaje": resultado.mensaje,
                    "fiesta": {
                        "id": fiesta.pk,
                        "nombre": fiesta.nombre,
                        "ciudad": fiesta.ciudad,
                        "capacidad_maxima": fiesta.capacidad_maxima,
                        "estado": fiesta.estado,
                    },
                },
                status=201,
            )
        return JsonResponse({"error": resultado.mensaje}, status=400)


# ─────────────────────────────────────────────
# Vista de creación de fiesta (formulario HTML)
# ─────────────────────────────────────────────

class CrearFiestaView(View):
    template_name = "fiestas/crear_fiesta.html"

    def get(self, request: HttpRequest):
        return render(request, self.template_name, {"frontend": "server"})

    def post(self, request: HttpRequest):
        datos = request.POST.dict()
        resultado = service.crear_fiesta(datos)
        if resultado.exito:
            messages.success(request, resultado.mensaje)
            return redirect("server:listar")
        else:
            messages.error(request, resultado.mensaje)
            return render(request, self.template_name, {"frontend": "server", "datos": datos})


class ListarFiestasView(View):
    template_name = "fiestas/listar_fiestas.html"

    def get(self, request: HttpRequest):
        fiestas = service.listar_fiestas()
        return render(request, self.template_name, {"fiestas": fiestas, "frontend": "server"})
