from io import BytesIO
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from PIL import Image
from rest_framework import status
from rest_framework.test import APITestCase
import tempfile

from menu.models import CategoriaMenu, InfoRestaurante, Plato

User = get_user_model()


def _imagen_prueba(nombre='test.jpg'):
    buf = BytesIO()
    Image.new('RGB', (100, 100), color=(234, 88, 12)).save(buf, format='JPEG')
    return SimpleUploadedFile(nombre, buf.getvalue(), content_type='image/jpeg')


@override_settings(MEDIA_ROOT=tempfile.mkdtemp())
class FudoRestAPITests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_superuser(
            username='cocina_admin',
            email='admin@fudo.cl',
            password='PasswordSeguro123!',
        )
        self.restaurante = InfoRestaurante.objects.create(
            nombre_fantasia='Fudo Bistro Test',
            direccion='Av. Providencia 1420',
            telefono_reservas='+56 9 1111 2222',
            horario_atencion='Lun - Sáb: 12:00 a 23:00',
            logo=_imagen_prueba('logo.jpg'),
            abierto_ahora=True,
        )
        self.cat_activa = CategoriaMenu.objects.create(
            nombre='Burgers',
            icono='🍔',
            orden=1,
            activa=True,
        )
        self.cat_inactiva = CategoriaMenu.objects.create(
            nombre='Oculta',
            icono='🚫',
            orden=2,
            activa=False,
        )
        self.plato = Plato.objects.create(
            codigo='PLT-001',
            nombre='Smash Burger',
            descripcion='Doble cheddar',
            precio=8990,
            imagen=_imagen_prueba('plato.jpg'),
            disponible=True,
            es_vegano=False,
            categoria=self.cat_activa,
        )

    def _obtener_tokens(self):
        resp = self.client.post(
            '/api/token/',
            {'username': 'cocina_admin', 'password': 'PasswordSeguro123!'},
            format='json',
        )
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertIn('access', resp.data)
        self.assertIn('refresh', resp.data)
        return resp.data

    def test_get_restaurante_publico_objeto_unico_y_url_absoluta(self):
        resp = self.client.get('/api/restaurante/', HTTP_ORIGIN='http://localhost:5173')
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertIsInstance(resp.data, dict)
        self.assertEqual(resp.data['nombre_fantasia'], 'Fudo Bistro Test')
        self.assertTrue(resp.data['abierto_ahora'])
        self.assertTrue(resp.data['logo'].startswith('http://'))
        self.assertEqual(resp['Access-Control-Allow-Origin'], 'http://localhost:5173')

    def test_get_categorias_solo_activas(self):
        resp = self.client.get('/api/categorias/')
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(len(resp.data), 1)
        self.assertEqual(resp.data[0]['nombre'], 'Burgers')

    def test_get_platos_incluye_categoria_nombre_y_url_absoluta(self):
        resp = self.client.get('/api/platos/')
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(len(resp.data), 1)
        plato = resp.data[0]
        self.assertEqual(plato['categoria_nombre'], 'Burgers')
        self.assertTrue(plato['imagen'].startswith('http://'))
        self.assertEqual(plato['precio'], 8990.0)

    def test_get_plato_detalle_publico(self):
        resp = self.client.get(f'/api/platos/{self.plato.id}/')
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(resp.data['codigo'], 'PLT-001')

    def test_mutaciones_sin_token_retornan_401(self):
        post_resp = self.client.post(
            '/api/platos/',
            {
                'codigo': 'PLT-002',
                'nombre': 'Sin Auth',
                'precio': 5000,
                'categoria': self.cat_activa.id,
            },
            format='json',
        )
        patch_resp = self.client.patch(
            f'/api/platos/{self.plato.id}/',
            {'disponible': False},
            format='json',
        )
        delete_resp = self.client.delete(f'/api/platos/{self.plato.id}/')

        self.assertEqual(post_resp.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(patch_resp.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(delete_resp.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_jwt_refresh_operativo(self):
        tokens = self._obtener_tokens()
        resp = self.client.post(
            '/api/token/refresh/',
            {'refresh': tokens['refresh']},
            format='json',
        )
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertIn('access', resp.data)

    def test_post_patch_delete_con_bearer_token(self):
        tokens = self._obtener_tokens()
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")

        # POST 201 con multipart/form-data (imagen incluida)
        create_resp = self.client.post(
            '/api/platos/',
            {
                'codigo': 'PLT-NEW-02',
                'nombre': 'Veggie Burger',
                'descripcion': '100% vegetal',
                'precio': 7500,
                'disponible': True,
                'es_vegano': True,
                'categoria': self.cat_activa.id,
                'imagen': _imagen_prueba('nuevo.jpg'),
            },
            format='multipart',
        )
        self.assertEqual(create_resp.status_code, status.HTTP_201_CREATED)
        nuevo_id = create_resp.data['id']

        # PATCH 200 (switch disponibilidad)
        patch_resp = self.client.patch(
            f'/api/platos/{nuevo_id}/',
            {'disponible': False},
            format='json',
        )
        self.assertEqual(patch_resp.status_code, status.HTTP_200_OK)
        self.assertFalse(patch_resp.data['disponible'])

        # DELETE 204
        delete_resp = self.client.delete(f'/api/platos/{nuevo_id}/')
        self.assertEqual(delete_resp.status_code, status.HTTP_204_NO_CONTENT)

    def test_validacion_precio_menor_o_igual_a_cero(self):
        tokens = self._obtener_tokens()
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")

        resp = self.client.post(
            '/api/platos/',
            {
                'codigo': 'PLT-BAD-01',
                'nombre': 'Gratis',
                'precio': 0,
                'categoria': self.cat_activa.id,
            },
            format='json',
        )
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('precio', resp.data)

    def test_validacion_codigo_reservado_tst(self):
        tokens = self._obtener_tokens()
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")

        resp = self.client.post(
            '/api/platos/',
            {
                'codigo': 'PLT-999-TST',
                'nombre': 'Plato Prueba',
                'precio': 5000,
                'categoria': self.cat_activa.id,
            },
            format='json',
        )
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('codigo', resp.data)
        self.assertEqual(str(resp.data['codigo'][0]), 'Codigo reservado para pruebas internas')
