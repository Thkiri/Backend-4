from io import BytesIO
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from PIL import Image, ImageDraw, ImageFont

from menu.models import CategoriaMenu, InfoRestaurante, Plato


def _crear_imagen_plato(titulo, subtitulo, color_fondo, color_acento):
    """Genera una imagen JPG limpia de 800x600 usando Pillow para el catálogo."""
    img = Image.new('RGB', (800, 600), color=color_fondo)
    draw = ImageDraw.Draw(img)

    # Marco decorativo y franja inferior
    draw.rectangle([(30, 30), (770, 570)], outline=color_acento, width=6)
    draw.ellipse([(260, 110), (540, 390)], fill=color_acento)
    draw.ellipse([(295, 145), (505, 355)], fill=color_fondo)
    draw.rectangle([(30, 420), (770, 570)], fill=color_acento)

    font_title = ImageFont.load_default(size=34)
    font_sub = ImageFont.load_default(size=22)

    draw.text((400, 465), titulo[:32], fill=(255, 255, 255), anchor='mm', font=font_title)
    draw.text((400, 520), subtitulo[:48], fill=(245, 245, 245), anchor='mm', font=font_sub)

    buffer = BytesIO()
    img.save(buffer, format='JPEG', quality=90)
    return ContentFile(buffer.getvalue())


def _crear_logo():
    """Genera un logo PNG de 400x400 para InfoRestaurante."""
    img = Image.new('RGBA', (400, 400), (24, 24, 27, 255))
    draw = ImageDraw.Draw(img)
    draw.ellipse([(30, 30), (370, 370)], fill=(234, 88, 12, 255))
    draw.ellipse([(58, 58), (342, 342)], fill=(24, 24, 27, 255))

    font_big = ImageFont.load_default(size=64)
    font_small = ImageFont.load_default(size=26)
    draw.text((200, 175), 'FUDO', fill=(255, 255, 255), anchor='mm', font=font_big)
    draw.text((200, 245), 'BISTRO & BAR', fill=(251, 146, 60), anchor='mm', font=font_small)

    buffer = BytesIO()
    img.save(buffer, format='PNG')
    return ContentFile(buffer.getvalue())


class Command(BaseCommand):
    help = 'Puebla la base de datos con 1 restaurante, 3 categorías y 9 platos con imágenes.'

    def handle(self, *args, **options):
        # 1. InfoRestaurante (modelo independiente)
        restaurante, created = InfoRestaurante.objects.get_or_create(
            nombre_fantasia='Fudo Bistro & Taproom',
            defaults={
                'direccion': 'Av. Providencia 1420, Santiago',
                'telefono_reservas': '+56 9 8765 4321',
                'horario_atencion': 'Lun - Sáb: 12:30 a 23:30 hrs',
                'abierto_ahora': True,
            },
        )
        if not restaurante.logo:
            restaurante.logo.save('fudo-logo.png', _crear_logo(), save=True)
        self.stdout.write(
            self.style.SUCCESS(
                f'Restaurante {"creado" if created else "verificado"}: {restaurante.nombre_fantasia}'
            )
        )

        # 2. Categorías (3 activas)
        categorias_data = [
            {'nombre': 'Burgers Artesanales', 'icono': '🍔', 'orden': 1, 'activa': True},
            {'nombre': 'Platos de Fondo', 'icono': '🍽️', 'orden': 2, 'activa': True},
            {'nombre': 'Coctelería y Bebestibles', 'icono': '🍸', 'orden': 3, 'activa': True},
        ]
        categorias = {}
        for cat_info in categorias_data:
            cat, _ = CategoriaMenu.objects.update_or_create(
                nombre=cat_info['nombre'],
                defaults=cat_info,
            )
            categorias[cat.nombre] = cat
        self.stdout.write(self.style.SUCCESS(f'Categorías activas listas: {len(categorias)}'))

        # 3. Platos (9 platos con fotografías, incluyendo opciones veganas)
        platos_data = [
            {
                'codigo': 'PLT-SMASH-01',
                'nombre': 'Doble Bacon Smash Burger',
                'descripcion': 'Doble medallón de 110g, queso cheddar americano, tocino ahumado crocante y salsa Fudo en pan brioche artesanal.',
                'precio': 8990,
                'disponible': True,
                'es_vegano': False,
                'categoria': 'Burgers Artesanales',
                'archivo': 'smash-burger.jpg',
                'colores': ((124, 45, 18), (234, 88, 12)),
            },
            {
                'codigo': 'PLT-CLSC-02',
                'nombre': 'Fudo Classic Cheeseburger',
                'descripcion': 'Medallón 160g a la plancha, doble cheddar fundido, cebolla caramelizada, pepinillos y mayonesa de ajo.',
                'precio': 7990,
                'disponible': True,
                'es_vegano': False,
                'categoria': 'Burgers Artesanales',
                'archivo': 'classic-cheese.jpg',
                'colores': ((146, 64, 14), (217, 119, 6)),
            },
            {
                'codigo': 'PLT-VEGB-03',
                'nombre': 'Green Garden Vegan Burger',
                'descripcion': 'Hamburguesa de porotos negros y quínoa, palta laminada, brotes de alfalfa y veganesa de cilantro en pan integral.',
                'precio': 8490,
                'disponible': True,
                'es_vegano': True,
                'categoria': 'Burgers Artesanales',
                'archivo': 'vegan-burger.jpg',
                'colores': ((20, 83, 45), (22, 163, 74)),
            },
            {
                'codigo': 'PLT-LOMO-04',
                'nombre': 'Lomo Vetado a las Brasas',
                'descripcion': 'Corte de 300g grillado al punto con mantequilla de romero, acompañado de papas rústicas y chimichurri de la casa.',
                'precio': 15990,
                'disponible': True,
                'es_vegano': False,
                'categoria': 'Platos de Fondo',
                'archivo': 'lomo-vetado.jpg',
                'colores': ((127, 29, 29), (220, 38, 38)),
            },
            {
                'codigo': 'PLT-SALM-05',
                'nombre': 'Salmón Austral en Costra de Sésamo',
                'descripcion': 'Filete de salmón sellado sobre puré cremoso de coliflor, espárragos salteados y reducción de maracuyá.',
                'precio': 14490,
                'disponible': True,
                'es_vegano': False,
                'categoria': 'Platos de Fondo',
                'archivo': 'salmon-austral.jpg',
                'colores': ((154, 52, 18), (249, 115, 22)),
            },
            {
                'codigo': 'PLT-BOWL-06',
                'nombre': 'Bowl Mediterráneo Vegano',
                'descripcion': 'Falafel horneado, hummus de betarraga, tabule de quínoa, tomates cherry confitados y aderezo tahini.',
                'precio': 10490,
                'disponible': True,
                'es_vegano': True,
                'categoria': 'Platos de Fondo',
                'archivo': 'bowl-vegano.jpg',
                'colores': ((22, 101, 52), (34, 197, 94)),
            },
            {
                'codigo': 'PLT-SOUR-07',
                'nombre': 'Pisco Sour Catedral',
                'descripcion': 'Pisco reservado 40°, jugo de limón de pica recién exprimido, goma artesanal y gotas de amargo de angostura.',
                'precio': 5990,
                'disponible': True,
                'es_vegano': False,
                'categoria': 'Coctelería y Bebestibles',
                'archivo': 'pisco-sour.jpg',
                'colores': ((113, 63, 18), (202, 138, 4)),
            },
            {
                'codigo': 'PLT-MOJI-08',
                'nombre': 'Mojito Frambuesa Sin Alcohol',
                'descripcion': 'Frambuesas maceradas, hojas frescas de menta, limón sutil, syrup de caña y agua gasificada bien fría.',
                'precio': 4490,
                'disponible': True,
                'es_vegano': True,
                'categoria': 'Coctelería y Bebestibles',
                'archivo': 'mojito-frambuesa.jpg',
                'colores': ((131, 24, 67), (219, 39, 119)),
            },
            {
                'codigo': 'PLT-LIMO-09',
                'nombre': 'Limonada Menta Jengibre',
                'descripcion': 'Limón recién exprimido, infusión natural de jengibre fresco, menta triturada y hielo frappé.',
                'precio': 3990,
                'disponible': True,
                'es_vegano': True,
                'categoria': 'Coctelería y Bebestibles',
                'archivo': 'limonada-menta.jpg',
                'colores': ((17, 94, 89), (20, 184, 166)),
            },
        ]

        total_creados = 0
        for item in platos_data:
            plato, created = Plato.objects.get_or_create(
                codigo=item['codigo'],
                defaults={
                    'nombre': item['nombre'],
                    'descripcion': item['descripcion'],
                    'precio': item['precio'],
                    'disponible': item['disponible'],
                    'es_vegano': item['es_vegano'],
                    'categoria': categorias[item['categoria']],
                },
            )
            if not plato.imagen:
                bg, accent = item['colores']
                img_content = _crear_imagen_plato(
                    item['nombre'],
                    f"{item['categoria']}  |  ${item['precio']:,} CLP".replace(',', '.'),
                    bg,
                    accent,
                )
                plato.imagen.save(item['archivo'], img_content, save=True)
            if created:
                total_creados += 1

        self.stdout.write(
            self.style.SUCCESS(
                f'Platos listos: {Plato.objects.count()} en total ({total_creados} creados en esta ejecución).'
            )
        )
