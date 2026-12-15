from django.contrib import admin
from .models import CategoriaMenu, InfoRestaurante, Plato


@admin.register(InfoRestaurante)
class InfoRestauranteAdmin(admin.ModelAdmin):
    list_display = ('nombre_fantasia', 'telefono_reservas', 'horario_atencion', 'abierto_ahora')
    list_editable = ('abierto_ahora',)


@admin.register(CategoriaMenu)
class CategoriaMenuAdmin(admin.ModelAdmin):
    list_display = ('orden', 'icono', 'nombre', 'activa')
    list_editable = ('activa',)
    list_filter = ('activa',)
    search_fields = ('nombre',)


@admin.register(Plato)
class PlatoAdmin(admin.ModelAdmin):
    list_display = ('codigo', 'nombre', 'categoria', 'precio', 'disponible', 'es_vegano')
    list_editable = ('disponible',)
    list_filter = ('categoria', 'disponible', 'es_vegano')
    search_fields = ('codigo', 'nombre', 'descripcion')
