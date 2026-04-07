"""
InvitadoRepository - Capa de acceso a datos para el modelo Invitado.
"""
from django.db import transaction
from fiestas.models import Invitado, Fiesta


class InvitadoRepository:

    @staticmethod
    def get_by_fiesta(fiesta_id: int):
        return Invitado.objects.filter(fiesta_id=fiesta_id, confirmado=True)

    @staticmethod
    def crear(fiesta: Fiesta, nombre: str, telefono: str = "") -> Invitado:
        with transaction.atomic():
            invitado = Invitado.objects.create(
                fiesta=fiesta,
                nombre=nombre,
                telefono=telefono,
                confirmado=True,
            )
            return invitado

    @staticmethod
    def count_by_fiesta(fiesta_id: int) -> int:
        return Invitado.objects.filter(fiesta_id=fiesta_id, confirmado=True).count()
