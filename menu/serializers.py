from rest_framework import serializers
from .models import CategoriaMenu, InfoRestaurante, Plato


class InfoRestauranteSerializer(serializers.ModelSerializer):
    class Meta:
        model = InfoRestaurante
        fields = [
            'id',
            'nombre_fantasia',
            'direccion',
            'telefono_reservas',
            'horario_atencion',
            'logo',
            'abierto_ahora',
        ]


class CategoriaMenuSerializer(serializers.ModelSerializer):
    class Meta:
        model = CategoriaMenu
        fields = ['id', 'nombre', 'icono', 'orden', 'activa']


class PlatoSerializer(serializers.ModelSerializer):
    categoria_nombre = serializers.ReadOnlyField(source='categoria.nombre')
    precio = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        coerce_to_string=False,
    )

    class Meta:
        model = Plato
        fields = [
            'id',
            'codigo',
            'nombre',
            'descripcion',
            'precio',
            'imagen',
            'disponible',
            'es_vegano',
            'categoria',
            'categoria_nombre',
        ]

    def validate_precio(self, value):
        if value <= 0:
            raise serializers.ValidationError('El precio debe ser mayor a cero.')
        return value

    def validate_codigo(self, value):
        if value.strip().upper().endswith('-TST'):
            raise serializers.ValidationError('Codigo reservado para pruebas internas')
        return value
