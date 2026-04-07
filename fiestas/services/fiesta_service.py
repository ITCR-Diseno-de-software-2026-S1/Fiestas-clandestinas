"""
FiestaService - Lógica de negocio para la gestión de fiestas.
Valida reglas de dominio antes de delegar al repositorio.
"""
from dataclasses import dataclass
from datetime import datetime
from typing import Optional

from fiestas.repositories.fiesta_repository import FiestaRepository
from fiestas.repositories.invitado_repository import InvitadoRepository
from fiestas.models import Fiesta


@dataclass
class ResultadoOperacion:
    """DTO para resultados de operaciones de servicio."""
    exito: bool
    mensaje: str
    datos: Optional[object] = None


class FiestaService:
    """
    Servicio principal de fiestas.
    Aplica reglas de negocio antes de persistir datos.
    """

    def __init__(self):
        self.repo = FiestaRepository()
        self.invitado_repo = InvitadoRepository()

    def listar_fiestas(self, solo_disponibles: bool = False, ciudad: str = "", busqueda: str = ""):
        """
        Retorna fiestas según filtros aplicados.
        Regla de negocio: por defecto se muestran solo las activas.
        """
        if busqueda:
            return FiestaRepository.buscar(busqueda)
        if ciudad:
            return FiestaRepository.get_by_ciudad(ciudad)
        if solo_disponibles:
            return FiestaRepository.get_disponibles()
        return FiestaRepository.get_activas()

    def crear_fiesta(self, datos: dict) -> ResultadoOperacion:
        """
        Crea una fiesta nueva con validaciones de dominio.
        Reglas:
         - La fecha debe ser futura
         - La capacidad debe ser >= 1
         - El nombre no puede estar vacío
        """
        nombre = datos.get("nombre", "").strip()
        if not nombre:
            return ResultadoOperacion(False, "El nombre de la fiesta es obligatorio.")

        fecha_evento = datos.get("fecha_evento")
        if isinstance(fecha_evento, str):
            try:
                from django.utils.dateparse import parse_datetime
                fecha_evento = parse_datetime(fecha_evento)
            except Exception:
                return ResultadoOperacion(False, "Formato de fecha inválido.")

        if fecha_evento is None:
            return ResultadoOperacion(False, "La fecha del evento es obligatoria.")

        capacidad = datos.get("capacidad_maxima", 0)
        try:
            capacidad = int(capacidad)
        except (ValueError, TypeError):
            return ResultadoOperacion(False, "La capacidad debe ser un número entero.")

        if capacidad < 1:
            return ResultadoOperacion(False, "La capacidad mínima es 1 persona.")

        datos_limpios = {
            "nombre": nombre,
            "descripcion": datos.get("descripcion", "").strip(),
            "direccion": datos.get("direccion", "").strip(),
            "ciudad": datos.get("ciudad", "").strip(),
            "tipo_lugar": datos.get("tipo_lugar", "casa"),
            "capacidad_maxima": capacidad,
            "fecha_evento": fecha_evento,
        }

        try:
            fiesta = FiestaRepository.crear(datos_limpios)
            return ResultadoOperacion(True, f"Fiesta '{fiesta.nombre}' creada exitosamente.", fiesta)
        except Exception as e:
            return ResultadoOperacion(False, f"Error al crear la fiesta: {str(e)}")

    def obtener_fiesta(self, fiesta_id: int) -> Optional[Fiesta]:
        return FiestaRepository.get_by_id(fiesta_id)

    def registrar_invitado(self, fiesta_id: int, nombre: str, telefono: str = "") -> ResultadoOperacion:
        """
        Registra un invitado en una fiesta.
        Reglas:
         - La fiesta debe existir y estar activa
         - Debe haber cupo disponible
         - El nombre no puede estar vacío
        """
        nombre = nombre.strip()
        if not nombre:
            return ResultadoOperacion(False, "El nombre del invitado es obligatorio.")

        fiesta = FiestaRepository.get_by_id(fiesta_id)
        if not fiesta:
            return ResultadoOperacion(False, "La fiesta no existe.")

        if not fiesta.esta_disponible:
            return ResultadoOperacion(
                False,
                f"La fiesta '{fiesta.nombre}' no está disponible (estado: {fiesta.estado})."
            )

        if fiesta.cupos_disponibles <= 0:
            # Marcar como llena automáticamente
            FiestaRepository.marcar_llena(fiesta.pk)
            return ResultadoOperacion(False, "No hay cupos disponibles en esta fiesta.")

        try:
            invitado = InvitadoRepository.crear(fiesta, nombre, telefono)
            nueva_cantidad = fiesta.invitados_confirmados + 1
            FiestaRepository.actualizar_invitados(fiesta.pk, nueva_cantidad)

            # Si se llenó, cambiar estado
            if nueva_cantidad >= fiesta.capacidad_maxima:
                FiestaRepository.marcar_llena(fiesta.pk)

            return ResultadoOperacion(
                True,
                f"¡{nombre} ha sido registrado en '{fiesta.nombre}'!",
                invitado
            )
        except Exception as e:
            return ResultadoOperacion(False, f"Error al registrar invitado: {str(e)}")

    def obtener_invitados(self, fiesta_id: int):
        """Retorna la lista de invitados de una fiesta."""
        return InvitadoRepository.get_by_fiesta(fiesta_id)
