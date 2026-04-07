"""
FiestaRepository - Capa de acceso a datos para el modelo Fiesta.
Encapsula todas las queries al ORM de Django. La capa de servicios
NO debe importar modelos directamente; debe usar este repositorio.
"""
from django.db import transaction
from django.db.models import Q, F
from fiestas.models import Fiesta


class FiestaRepository:

    @staticmethod
    def get_all():
        return Fiesta.objects.all()

    @staticmethod
    def get_activas():
        return Fiesta.objects.filter(estado=Fiesta.Estado.ACTIVA)

    @staticmethod
    def get_disponibles():
        return Fiesta.objects.filter(
            estado=Fiesta.Estado.ACTIVA,
            invitados_confirmados__lt=F('capacidad_maxima'),
        )

    @staticmethod
    def get_by_id(fiesta_id: int):
        try:
            return Fiesta.objects.get(pk=fiesta_id)
        except Fiesta.DoesNotExist:
            return None

    @staticmethod
    def get_by_ciudad(ciudad: str):
        return Fiesta.objects.filter(ciudad__icontains=ciudad, estado=Fiesta.Estado.ACTIVA)

    @staticmethod
    def crear(datos: dict) -> Fiesta:
        with transaction.atomic():
            fiesta = Fiesta(**datos)
            fiesta.save()
            return fiesta

    @staticmethod
    def actualizar_invitados(fiesta_id: int, nueva_cantidad: int) -> bool:
        with transaction.atomic():
            updated = Fiesta.objects.filter(pk=fiesta_id).update(
                invitados_confirmados=nueva_cantidad
            )
            return updated > 0

    @staticmethod
    def marcar_llena(fiesta_id: int):
        Fiesta.objects.filter(pk=fiesta_id).update(estado=Fiesta.Estado.LLENA)

    @staticmethod
    def buscar(query: str):
        return Fiesta.objects.filter(
            Q(nombre__icontains=query)
            | Q(ciudad__icontains=query)
            | Q(direccion__icontains=query),
            estado=Fiesta.Estado.ACTIVA,
        )
