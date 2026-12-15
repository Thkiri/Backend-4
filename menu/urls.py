from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import CategoriaMenuListView, InfoRestauranteView, PlatoViewSet

router = DefaultRouter()
router.register(r'platos', PlatoViewSet, basename='plato')

urlpatterns = [
    path('restaurante/', InfoRestauranteView.as_view(), name='info-restaurante'),
    path('categorias/', CategoriaMenuListView.as_view(), name='lista-categorias'),
    path('', include(router.urls)),
]
