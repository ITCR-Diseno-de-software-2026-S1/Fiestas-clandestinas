from django.contrib import admin
from fiestas.models import Fiesta, Invitado


@admin.register(Fiesta)
class FiestaAdmin(admin.ModelAdmin):
    list_display = ["nombre", "ciudad", "tipo_lugar", "capacidad_maxima", "invitados_confirmados", "estado", "fecha_evento"]
    list_filter = ["estado", "tipo_lugar", "ciudad"]
    search_fields = ["nombre", "ciudad", "direccion"]
    readonly_fields = ["fecha_creacion", "fecha_actualizacion"]


@admin.register(Invitado)
class InvitadoAdmin(admin.ModelAdmin):
    list_display = ["nombre", "fiesta", "telefono", "confirmado", "fecha_registro"]
    list_filter = ["confirmado", "fiesta"]
    search_fields = ["nombre", "telefono"]
