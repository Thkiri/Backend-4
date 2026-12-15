Bitácora de Prompts IA — Proyecto Fudo REST (Formato RTCF)

Asignatura: Programación Back End (`TI3041`) — INACAP
Evaluación: Sumativa Final Hito 4 (30%)
Arquitectura:Back-End desacoplado en Django 5 + DRF + SimpleJWT (`http://127.0.0.1:8000`) consumido por cliente Front-End en Vite (`http://localhost:5173`)
Metodología de documentación: Formato RTCF (*Rol, Tarea, Contexto, Formato*)


Prompt 1: Automatización de Carga de Datos de Prueba con Imágenes

Rol (R): Actúa como un Ingeniero Back-End enfocado en productividad de pruebas y reproducibilidad en Django.

Tarea (T): Crear un 'management command' idempotente en `menu/management/commands/poblar_datos.py` que poble la base de datos con 1 restaurante (con logo), 3 categorías activas y 9 platos con fotografías reales generadas con Pillow en `media/logos/` y `media/platos/`.

Contexto (C): La evaluación exige contar con los datos del local, 3 categorías y al menos 8 platos con imágenes visibles en `/media/` para validar el despliegue en vivo en `http://localhost:5173`, manteniendo la capacidad de editarlos desde Django Admin (`/admin/`).

Formato (F): Comando ejecutable vía `python manage.py poblar_datos` usando `get_or_create` / `update_or_create` para evitar duplicados en ejecuciones repetidas.

Resultado aplicado: Comando `poblar_datos` ejecutado con éxito: 1 `InfoRestaurante` con logo PNG, 3 `CategoriaMenu` activas y 9 `Plato` (incluyendo opciones veganas) con imágenes JPG servidas desde `/media/`.




Prompt 2: Creación de Tests Automatizados en `menu/tests.py`

Rol (R): Actúa como un Ingeniero QA Back-End en Django 5 y Django REST Framework (`APITestCase`).

Tarea (T): Implementar la clase `FudoRestAPITests(APITestCase)` en `menu/tests.py` con datos de prueba aislados (`setUp`), generación de imágenes JPEG en memoria mediante Pillow (`_imagen_prueba`) y un `MEDIA_ROOT` temporal (`@override_settings(MEDIA_ROOT=tempfile.mkdtemp())`) para probar cada endpoint y regla de negocio sin ensuciar la carpeta `media/` real.

Contexto (C): El archivo `menu/tests.py` debe validar en una sola ejecución (`python manage.py test -v 2`) todo el contrato de Fudo REST usando como fixture un superusuario (`cocina_admin`), un `InfoRestaurante` con logo, una `CategoriaMenu` activa y una inactiva, y un `Plato` base (`PLT-001`) con imagen.

Formato (F): Archivo `menu/tests.py` con 9 métodos `test_*` independientes y método auxiliar `_obtener_tokens()` para autenticar con `Bearer <access>`.



Prompt 3: Auditoría y Evaluación Final de Seguridad (JWT, CORS y Validaciones)

Rol (R): Actúa como un Auditor de Seguridad de Aplicaciones Web (AppSec) experto en Django REST Framework, SimpleJWT y CORS.

Tarea (T): Auditar la configuración de seguridad del Back-End completo y escribir una suite de pruebas automatizadas en `menu/tests.py` que verifique autenticación JWT, protección de mutaciones, política CORS y validaciones de integridad de datos.

Contexto (C): En la arquitectura desacoplada de Fudo REST, las operaciones de lectura (`GET`) deben ser públicas (`AllowAny` / `IsAuthenticatedOrReadOnly`), mientras que las operaciones de mutación de cocina (`POST /api/platos/`, `PATCH /api/platos/<id>/`, `DELETE /api/platos/<id>/`) deben exigir un token JWT válido en la cabecera `Authorization: Bearer <access_token>` emitido por `POST /api/token/` y renovable vía `POST /api/token/refresh/`. Además, se debe comprobar que CORS solo autorice los orígenes locales de Vite (`http://localhost:5173` y `http://127.0.0.1:5173`) y que las reglas de negocio rechacen entradas inválidas con `400 Bad Request`.

Formato (F): Lista de hallazgos/verificaciones de seguridad y clase `APITestCase` ejecutable con `python manage.py test`.

Resultados de la auditoría de seguridad:
1 Autenticación JWT (`rest_framework_simplejwt`):
   `rest_framework_simplejwt` registrado en `INSTALLED_APPS` y `JWTAuthentication` activo como mecanismo principal en `DEFAULT_AUTHENTICATION_CLASSES`.
   `POST /api/token/` retorna par `access` + `refresh` (`200 OK`) y `POST /api/token/refresh/` renueva el `access` token (`200 OK`).

2 Control de Acceso en Mutaciones (`IsAuthenticatedOrReadOnly`):
    Verificado mediante tests que `POST /api/platos/`, `PATCH /api/platos/<id>/` y `DELETE /api/platos/<id>/` sin cabecera `Authorization` responden **`401 Unauthorized`**.
   Con cabecera `Authorization: Bearer <access_token>`, responden **`201 Created`**, **`200 OK`** y **`204 No Content`** respectivamente.

3 Política CORS restrictiva:
   `CorsMiddleware` en primera posición de `MIDDLEWARE`.
    No se utiliza `CORS_ALLOW_ALL_ORIGINS = True`; únicamente se autorizan explícitamente `http://localhost:5173` y `http://127.0.0.1:5173`.

4.Validación de Integridad de Datos:
    `validate_precio`: rechaza valores `<= 0` con `400 Bad Request`.
   `validate_codigo`: rechaza códigos finalizados en `'-TST'` con `400 Bad Request` y mensaje `'Codigo reservado para pruebas internas'`.

5 Verificación automatizada:
   Suite de 9 pruebas en `menu/tests.py` ejecutada con `python manage.py test -v 2`: 9/9 pruebas aprobadas (`OK`).

