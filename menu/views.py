from rest_framework import status
from rest_framework.generics import ListAPIView
from rest_framework.permissions import AllowAny, IsAuthenticatedOrReadOnly
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.viewsets import ModelViewSet

from .models import CategoriaMenu, InfoRestaurante, Plato
from .serializers import (
    CategoriaMenuSerializer,
    InfoRestauranteSerializer,
    PlatoSerializer,
)


class InfoRestauranteView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        restaurante = InfoRestaurante.objects.first()
        if not restaurante:
            return Response(
                {'detail': 'No hay información del restaurante registrada.'},
                status=status.HTTP_404_NOT_FOUND,
            )
        serializer = InfoRestauranteSerializer(restaurante, context={'request': request})
        return Response(serializer.data, status=status.HTTP_200_OK)


class CategoriaMenuListView(ListAPIView):
    permission_classes = [AllowAny]
    serializer_class = CategoriaMenuSerializer

    def get_queryset(self):
        return CategoriaMenu.objects.filter(activa=True).order_by('orden', 'id')


class PlatoViewSet(ModelViewSet):
    queryset = Plato.objects.select_related('categoria').all()
    serializer_class = PlatoSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
