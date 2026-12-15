from django.db import models


class InfoRestaurante(models.Model):
    nombre_fantasia = models.CharField(max_length=150)
    direccion = models.CharField(max_length=255)
    telefono_reservas = models.CharField(max_length=30)
    horario_atencion = models.CharField(max_length=120)
    logo = models.ImageField(upload_to='logos/', blank=True, null=True)
    abierto_ahora = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Información del Restaurante'
        verbose_name_plural = 'Información del Restaurante'

    def __str__(self):
        return self.nombre_fantasia


class CategoriaMenu(models.Model):
    nombre = models.CharField(max_length=100)
    icono = models.CharField(max_length=20, blank=True, default='🍽️')
    orden = models.PositiveIntegerField(default=1)
    activa = models.BooleanField(default=True)

    class Meta:
        ordering = ['orden', 'id']
        verbose_name = 'Categoría del Menú'
        verbose_name_plural = 'Categorías del Menú'

    def __str__(self):
        return self.nombre


class Plato(models.Model):
    codigo = models.CharField(max_length=50, unique=True)
    nombre = models.CharField(max_length=150)
    descripcion = models.TextField(blank=True)
    precio = models.DecimalField(max_digits=10, decimal_places=2)
    imagen = models.ImageField(upload_to='platos/', blank=True, null=True)
    disponible = models.BooleanField(default=True)
    es_vegano = models.BooleanField(default=False)
    categoria = models.ForeignKey(
        CategoriaMenu,
        on_delete=models.CASCADE,
        related_name='platos',
    )

    class Meta:
        ordering = ['categoria__orden', 'id']
        verbose_name = 'Plato'
        verbose_name_plural = 'Platos'

    def __str__(self):
        return f'{self.codigo} - {self.nombre}'
