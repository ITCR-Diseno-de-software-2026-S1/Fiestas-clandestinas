"""
Capa de Modelo (Model Layer)
----------------------------
Define la estructura de datos persistida en SQLite.
"""
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator


class Fiesta(models.Model):
    class Estado(models.TextChoices):
        ACTIVA = "activa", "Activa"
        LLENA = "llena", "Llena"
        CANCELADA = "cancelada", "Cancelada"

    nombre = models.CharField(max_length=200)
    descripcion = models.TextField(blank=True)
    direccion = models.CharField(max_length=300)
    ciudad = models.CharField(max_length=100)
    tipo_lugar = models.CharField(
        max_length=50,
        choices=[("casa", "Casa"), ("finca", "Finca"), ("apartamento", "Apartamento")],
        default="casa",
    )
    capacidad_maxima = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(500)]
    )
    invitados_confirmados = models.PositiveIntegerField(default=0)
    estado = models.CharField(max_length=20, choices=Estado.choices, default=Estado.ACTIVA)
    fecha_evento = models.DateTimeField()
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "fiestas"
        ordering = ["-fecha_evento"]

    def __str__(self):
        return f"{self.nombre} - {self.ciudad}"

    @property
    def cupos_disponibles(self):
        return max(0, self.capacidad_maxima - self.invitados_confirmados)

    @property
    def porcentaje_ocupacion(self):
        if self.capacidad_maxima == 0:
            return 0
        return int((self.invitados_confirmados / self.capacidad_maxima) * 100)

    @property
    def esta_disponible(self):
        return self.estado == self.Estado.ACTIVA and self.cupos_disponibles > 0


class Invitado(models.Model):
    fiesta = models.ForeignKey(Fiesta, on_delete=models.CASCADE, related_name="invitados")
    nombre = models.CharField(max_length=150)
    telefono = models.CharField(max_length=20, blank=True)
    fecha_registro = models.DateTimeField(auto_now_add=True)
    confirmado = models.BooleanField(default=True)

    class Meta:
        db_table = "invitados"
        ordering = ["-fecha_registro"]

    def __str__(self):
        return f"{self.nombre} -> {self.fiesta.nombre}"
