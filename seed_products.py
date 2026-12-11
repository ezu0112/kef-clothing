import os
import django
import shutil
from pathlib import Path

os.environ.setdefault(
    'DJANGO_SETTINGS_MODULE',
    'config.settings'
)

django.setup()

from django.conf import settings
from django.utils.text import slugify
from shop.models import Category, Product
from shop.views import get_catalog


# 1. Хуучин бүтээгдэхүүний мэдээллийг авах
items, categories = get_catalog()


# 2. Ангиллуудыг өгөгдлийн санд оруулах
for slug, name in categories:

    if not slug:
        continue

    Category.objects.update_or_create(
        slug=slug,
        defaults={'name': name}
    )


# 3. Зургийн хавтас тохируулах
static_dir = (
    settings.BASE_DIR / 'shop' / 'static'
)

media_dir = Path(settings.MEDIA_ROOT) / 'products'

media_dir.mkdir(parents=True, exist_ok=True)


# 4. Зураг хуулах функц
def copy_image(image_path):

    source = static_dir / image_path

    if source.exists():
        destination = media_dir / source.name

        shutil.copy2(source, destination)

        return f'products/{source.name}'

    print(f'Зураг олдсонгүй: {image_path}')

    return ''


# 5. Бүтээгдэхүүнүүдийг бүртгэх
for item in items:

    category = Category.objects.get(
        slug=item['category']
    )

    image = copy_image(item['image'])

    hover_image = copy_image(
        item['hover_image']
    )

    slug = slugify(
        item['name']
    ) + '-' + str(item['id'])

    Product.objects.update_or_create(
        slug=slug,

        defaults={
            'category': category,
            'name': item['name'],
            'description': (
                f"{item['name']} - KEF Clothing"
            ),
            'price': item['price'],
            'old_price': item['old_price'] or None,
            'image': image,
            'hover_image': hover_image,
            'sizes': 'S,M,L,XL',
            'stock': 0 if item['sold_out'] else 20,
            'is_new': item['image'].split('/')[-1].startswith('suuld'),
            'is_featured': item['featured'],
            'is_active': True,
            'is_bestseller': item['bestseller'],
        }
    )

    print(f"Бүртгэгдлээ: {item['name']}")


# 6. Үр дүн
print('\n----- ҮР ДҮН -----')

print('Ангиллын тоо:', Category.objects.count())

print('Бүтээгдэхүүний тоо:', Product.objects.count())

print('Өгөгдөл амжилттай бүртгэгдлээ.')