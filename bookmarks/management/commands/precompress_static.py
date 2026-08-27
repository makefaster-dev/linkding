import gzip
import os

from django.conf import settings
from django.core.management.base import BaseCommand

# Text-based formats that compress well; binary image formats are skipped
COMPRESSIBLE_EXTENSIONS = {".css", ".js", ".svg", ".txt", ".json", ".map", ".html"}
# Don't bother writing a sibling that saves less than this
MIN_SAVINGS_BYTES = 256


class Command(BaseCommand):
    help = (
        "Generate gzip-compressed siblings for text-based static files so the "
        "web server can serve them directly to clients that accept gzip"
    )

    def handle(self, *args, **options):
        static_root = settings.STATIC_ROOT
        compressed = 0
        for root, _, files in os.walk(static_root):
            for name in files:
                ext = os.path.splitext(name)[1].lower()
                if ext not in COMPRESSIBLE_EXTENSIONS:
                    continue
                path = os.path.join(root, name)
                with open(path, "rb") as f:
                    data = f.read()
                gz_data = gzip.compress(data, compresslevel=9)
                if len(data) - len(gz_data) < MIN_SAVINGS_BYTES:
                    continue
                with open(path + ".gz", "wb") as f:
                    f.write(gz_data)
                compressed += 1
        self.stdout.write(f"Compressed {compressed} static files")
