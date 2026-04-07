"""
Tests unitarios e integración para el monolito de Fiestas.
Cubre las tres capas: Model, Repository, Service.
"""
from datetime import timedelta
from django.test import TestCase, Client
from django.utils import timezone
from django.urls import reverse

from fiestas.models import Fiesta, Invitado
from fiestas.repositories.fiesta_repository import FiestaRepository
from fiestas.repositories.invitado_repository import InvitadoRepository
from fiestas.services.fiesta_service import FiestaService


def make_fiesta(**kwargs):
    """Helper para crear fiestas en tests."""
    defaults = {
        "nombre": "Fiesta Test",
        "direccion": "Calle 1",
        "ciudad": "San José",
        "tipo_lugar": "casa",
        "capacidad_maxima": 10,
        "fecha_evento": timezone.now() + timedelta(days=5),
    }
    defaults.update(kwargs)
    return Fiesta.objects.create(**defaults)


# ──────────────────────────────────────────
# Capa: Modelo
# ──────────────────────────────────────────

class FiestaModelTest(TestCase):

    def test_cupos_disponibles(self):
        fiesta = make_fiesta(capacidad_maxima=10, invitados_confirmados=3)
        self.assertEqual(fiesta.cupos_disponibles, 7)

    def test_porcentaje_ocupacion(self):
        fiesta = make_fiesta(capacidad_maxima=10, invitados_confirmados=5)
        self.assertEqual(fiesta.porcentaje_ocupacion, 50)

    def test_esta_disponible_activa_con_cupos(self):
        fiesta = make_fiesta(capacidad_maxima=10, invitados_confirmados=0)
        self.assertTrue(fiesta.esta_disponible)

    def test_no_disponible_si_llena(self):
        fiesta = make_fiesta(capacidad_maxima=5, invitados_confirmados=5, estado="llena")
        self.assertFalse(fiesta.esta_disponible)

    def test_str(self):
        fiesta = make_fiesta(nombre="Mi Fiesta", ciudad="Cartago")
        self.assertIn("Mi Fiesta", str(fiesta))


# ──────────────────────────────────────────
# Capa: Repositorio
# ──────────────────────────────────────────

class FiestaRepositoryTest(TestCase):

    def setUp(self):
        self.f1 = make_fiesta(nombre="Activa", ciudad="San José", estado="activa")
        self.f2 = make_fiesta(nombre="Llena", ciudad="Cartago", estado="llena")

    def test_get_activas_solo_retorna_activas(self):
        activas = FiestaRepository.get_activas()
        self.assertEqual(activas.count(), 1)
        self.assertEqual(activas.first().nombre, "Activa")

    def test_get_by_id_existente(self):
        fiesta = FiestaRepository.get_by_id(self.f1.pk)
        self.assertIsNotNone(fiesta)
        self.assertEqual(fiesta.nombre, "Activa")

    def test_get_by_id_inexistente(self):
        fiesta = FiestaRepository.get_by_id(99999)
        self.assertIsNone(fiesta)

    def test_buscar_por_ciudad(self):
        resultados = FiestaRepository.get_by_ciudad("San")
        self.assertEqual(resultados.count(), 1)

    def test_crear_fiesta(self):
        datos = {
            "nombre": "Nueva Fiesta",
            "direccion": "Km 2",
            "ciudad": "Heredia",
            "tipo_lugar": "finca",
            "capacidad_maxima": 30,
            "fecha_evento": timezone.now() + timedelta(days=10),
        }
        fiesta = FiestaRepository.crear(datos)
        self.assertEqual(fiesta.nombre, "Nueva Fiesta")
        self.assertEqual(Fiesta.objects.count(), 3)


# ──────────────────────────────────────────
# Capa: Servicio (Lógica de Negocio)
# ──────────────────────────────────────────

class FiestaServiceTest(TestCase):

    def setUp(self):
        self.service = FiestaService()
        self.fiesta = make_fiesta(capacidad_maxima=5)

    def test_crear_fiesta_valida(self):
        datos = {
            "nombre": "Test Service",
            "direccion": "Calle 5",
            "ciudad": "Alajuela",
            "tipo_lugar": "casa",
            "capacidad_maxima": "20",
            "fecha_evento": (timezone.now() + timedelta(days=3)).isoformat(),
        }
        resultado = self.service.crear_fiesta(datos)
        self.assertTrue(resultado.exito)
        self.assertIsNotNone(resultado.datos)

    def test_crear_fiesta_sin_nombre_falla(self):
        resultado = self.service.crear_fiesta({"nombre": "", "capacidad_maxima": 10})
        self.assertFalse(resultado.exito)
        self.assertIn("nombre", resultado.mensaje.lower())

    def test_crear_fiesta_capacidad_cero_falla(self):
        resultado = self.service.crear_fiesta({
            "nombre": "Test",
            "capacidad_maxima": 0,
            "fecha_evento": (timezone.now() + timedelta(days=2)).isoformat(),
        })
        self.assertFalse(resultado.exito)

    def test_registrar_invitado_exitoso(self):
        resultado = self.service.registrar_invitado(self.fiesta.pk, "Ana López")
        self.assertTrue(resultado.exito)
        self.fiesta.refresh_from_db()
        self.assertEqual(self.fiesta.invitados_confirmados, 1)

    def test_registrar_invitado_sin_nombre_falla(self):
        resultado = self.service.registrar_invitado(self.fiesta.pk, "")
        self.assertFalse(resultado.exito)

    def test_registrar_invitado_fiesta_inexistente(self):
        resultado = self.service.registrar_invitado(99999, "Juan")
        self.assertFalse(resultado.exito)

    def test_fiesta_se_marca_llena_al_completarse(self):
        fiesta = make_fiesta(capacidad_maxima=1)
        self.service.registrar_invitado(fiesta.pk, "Solo uno")
        fiesta.refresh_from_db()
        self.assertEqual(fiesta.estado, Fiesta.Estado.LLENA)


# ──────────────────────────────────────────
# Integración: HTTP / Vistas
# ──────────────────────────────────────────

class FiestasAPITest(TestCase):

    def setUp(self):
        self.client = Client()
        self.fiesta = make_fiesta()

    def test_get_fiestas_retorna_200(self):
        response = self.client.get("/api/fiestas")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("fiestas", data)
        self.assertIn("total", data)

    def test_post_fiesta_valida_retorna_201(self):
        import json
        payload = {
            "nombre": "API Fiesta",
            "direccion": "Calle API",
            "ciudad": "San José",
            "tipo_lugar": "casa",
            "capacidad_maxima": 30,
            "fecha_evento": (timezone.now() + timedelta(days=7)).isoformat(),
        }
        response = self.client.post(
            "/api/fiestas",
            data=json.dumps(payload),
            content_type="application/json"
        )
        self.assertEqual(response.status_code, 201)
        self.assertIn("fiesta", response.json())

    def test_post_fiesta_invalida_retorna_400(self):
        import json
        response = self.client.post(
            "/api/fiestas",
            data=json.dumps({"nombre": ""}),
            content_type="application/json"
        )
        self.assertEqual(response.status_code, 400)

    def test_vista_invitados_retorna_200(self):
        response = self.client.get("/invitados/")
        self.assertEqual(response.status_code, 200)

    def test_vista_localizacion_retorna_200(self):
        response = self.client.get("/localizacion/")
        self.assertEqual(response.status_code, 200)

    def test_vista_server_retorna_200(self):
        response = self.client.get("/server/")
        self.assertEqual(response.status_code, 200)
