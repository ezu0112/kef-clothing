import os
import django
from pathlib import Path

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from django.conf import settings
from django.core.files import File
from django.core.files.storage import default_storage
from shop.models import Product

uploaded = 0
skipped = 0
missing = 0

for product in Product.objects.all():

    for image in [product.image, product.hover_image]:

        if not image:
            continue

        name = image.name

        local_path = Path(settings.MEDIA_ROOT) / name

        if not local_path.exists():
            local_path = (
                settings.BASE_DIR
                / "shop"
                / "static"
                / "shop"
                / "images"
                / Path(name).name
            )

        if default_storage.exists(name):
            print("SKIPPED:", name)
            skipped += 1
            continue

        if not local_path.exists():
            print("NOT FOUND:", name)
            missing += 1
            continue

        with open(local_path, "rb") as f:
            saved_name = default_storage.save(name, File(f))

        if saved_name != name:
            raise RuntimeError(f"Unexpected storage path: {saved_name}")

        print("UPLOADED:", name)
        uploaded += 1

print("-------------------------")
print("Uploaded:", uploaded)
print("Skipped:", skipped)
print("Missing:", missing)
print("DONE")
