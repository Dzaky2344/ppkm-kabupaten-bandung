import io
import os
import re
from urllib.parse import parse_qs, urlparse
from PIL import Image, UnidentifiedImageError

import requests
import cloudinary
import cloudinary.uploader

from django.core.management.base import BaseCommand, CommandError

from apps.businesses.models import Business, BusinessImage


def get_drive_file_id(url):
    """Extract a Google Drive file ID from common share-link formats."""
    parsed = urlparse(url)
    if "drive.google.com" not in parsed.netloc:
        return None

    query = parse_qs(parsed.query)
    if query.get("id"):
        return query["id"][0]

    match = re.search(r"/file/d/([^/]+)", parsed.path)
    if match:
        return match.group(1)

    return None

def validate_image(data):
    try:
        with Image.open(io.BytesIO(data)) as img:
            img.verify()

        with Image.open(io.BytesIO(data)) as img:
            image_format = img.format

        supported_formats = {
            "JPEG", "PNG", "WEBP", "GIF", "BMP", "TIFF", "ICO","MPO"
        }

        if image_format not in supported_formats:
            raise ValueError(
                f"Format gambar tidak didukung: {image_format}"
            )

        return image_format

    except UnidentifiedImageError:
        raise ValueError(
            "File tidak dikenali sebagai gambar. "
        )

def download_drive_file(url):
    file_id = get_drive_file_id(url)
    if not file_id:
        raise ValueError("URL bukan link Google Drive yang dikenali.")

    session = requests.Session()
    download_url = "https://drive.google.com/uc"
    response = session.get(
        download_url,
        params={"export": "download", "id": file_id},
        timeout=90,
    )
    response.raise_for_status()

    content_type = response.headers.get("Content-Type", "").lower()

    # Google Drive may show a virus-scan confirmation page for larger files.
    if "text/html" in content_type or response.content[:20].lower().startswith(b"<!doctype html"):
        confirm_token = None
        for cookie_name, cookie_value in session.cookies.items():
            if cookie_name.startswith("download_warning"):
                confirm_token = cookie_value
                break

        if not confirm_token:
            match = re.search(r'confirm=([0-9A-Za-z_]+)', response.text)
            if match:
                confirm_token = match.group(1)

        if not confirm_token:
            raise ValueError(
                "Google Drive tidak memberikan file secara langsung. "
                "Pastikan akses file disetel ke 'Siapa saja yang memiliki link'."
            )

        response = session.get(
            download_url,
            params={"export": "download", "id": file_id, "confirm": confirm_token},
            timeout=90,
        )
        response.raise_for_status()
        content_type = response.headers.get("Content-Type", "").lower()

    data = response.content
    if not data or "text/html" in content_type:
        raise ValueError("Unduhan yang diterima bukan file gambar/dokumen.")

    # Avoid uploading an HTML error/login page as if it were an image.
    if data[:100].lstrip().lower().startswith((b"<!doctype html", b"<html")):
        raise ValueError("Google Drive mengembalikan halaman HTML, bukan file.")

    return data, file_id


class Command(BaseCommand):
    help = (
        "Migrate foto usaha dan file sertifikat dari Google Drive ke Cloudinary, "
        "lalu memperbarui URL pada database."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Uji akses dan unduhan Google Drive tanpa mengunggah atau mengubah database.",
        )
        parser.add_argument(
            "--limit",
            type=int,
            default=None,
            help="Batasi jumlah record yang diproses untuk pengujian.",
        )

    def handle(self, *args, **options):
        cloud_name = os.environ.get("CLOUDINARY_CLOUD_NAME")
        api_key = os.environ.get("CLOUDINARY_API_KEY")
        api_secret = os.environ.get("CLOUDINARY_API_SECRET")

        if not all([cloud_name, api_key, api_secret]):
            raise CommandError(
                "Credential Cloudinary belum lengkap. Periksa "
                "CLOUDINARY_CLOUD_NAME, CLOUDINARY_API_KEY, dan CLOUDINARY_API_SECRET "
                "di file .env."
            )

        cloudinary.config(
            cloud_name=cloud_name,
            api_key=api_key,
            api_secret=api_secret,
            secure=True,
        )

        dry_run = options["dry_run"]
        limit = options["limit"]

        logo_records = list(
            Business.objects.exclude(logo_url="")
            .exclude(logo_url__isnull=True)
            .order_by("id")
        )
        certificate_records = list(
            BusinessImage.objects.exclude(image_url="")
            .exclude(image_url__isnull=True)
            .order_by("id")
        )

        # Only migrate Google Drive links. Other URLs are left untouched.
        tasks = []
        for business in logo_records:
            if get_drive_file_id(business.logo_url):
                tasks.append(("logo", business))
        for business_image in certificate_records:
            if get_drive_file_id(business_image.image_url):
                tasks.append(("certificate", business_image))

        if limit is not None:
            tasks = tasks[:limit]

        self.stdout.write(f"Link Google Drive yang ditemukan: {len(tasks)}")
        if dry_run:
            self.stdout.write(self.style.WARNING("Mode DRY RUN: tidak ada upload/perubahan database."))

        migrated = 0
        failed = 0
        skipped = 0

        for kind, obj in tasks:
            source_url = obj.logo_url if kind == "logo" else obj.image_url
            label = f"{kind} record ID {obj.pk}"

            try:
                file_data, drive_file_id = download_drive_file(source_url)
                if (kind, obj.pk) in [
                    ("logo", 22),
                    ("logo", 24),
                    ("logo", 75),
                    ("logo", 77),
                    ("logo", 103),
                    ("certificate", 54),
                ]:
                    self.stdout.write(
                        f"[DEBUG] {label} | "
                        f"Content awal: {file_data[:100]!r} | "
                        f"Ukuran: {len(file_data)} bytes"
                 )

                # Logo field is intended for an image; certificates may be images or PDFs.
                if kind == "logo":
                    image_format = validate_image(file_data)
                    

                if dry_run:
                    self.stdout.write(self.style.SUCCESS(f"[OK] {label}: file berhasil diunduh ({len(file_data)} bytes)."))
                    migrated += 1
                    continue

                folder = "ppkm/business-logos" if kind == "logo" else "ppkm/certificates"
                public_id = f"{kind}-{obj.pk}"
                upload_result = cloudinary.uploader.upload(
                    io.BytesIO(file_data),
                    folder=folder,
                    public_id=public_id,
                    resource_type="auto",
                    overwrite=True,
                    unique_filename=False,
                )
                new_url = upload_result.get("secure_url")
                if not new_url:
                    raise ValueError("Cloudinary tidak mengembalikan secure_url.")

                if kind == "logo":
                    obj.logo_url = new_url
                    obj.save(update_fields=["logo_url"])
                else:
                    obj.image_url = new_url
                    obj.save(update_fields=["image_url"])

                self.stdout.write(self.style.SUCCESS(f"[MIGRATED] {label}"))
                migrated += 1

            except Exception as exc:
                failed += 1
                self.stderr.write(self.style.ERROR(f"[FAILED] {label}: {exc}"))

        self.stdout.write("")
        self.stdout.write(f"Berhasil: {migrated}")
        self.stdout.write(f"Gagal: {failed}")
        self.stdout.write(f"Dilewati: {skipped}")

        if dry_run:
            self.stdout.write(
                self.style.WARNING(
                    "Jika hasil DRY RUN berhasil, jalankan command tanpa --dry-run untuk migrasi sebenarnya."
                )
            )
