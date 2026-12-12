"""
Import data anggota/usaha PPKM dari file Excel ke tabel Business.

Jalankan dari root project Django:
python manage.py import_ppkm_members "path/ke/_ANGGOTA PPKM.xlsx"

Mode simulasi:
python manage.py import_ppkm_members "path/ke/_ANGGOTA PPKM.xlsx" --dry-run

Catatan:
- Tidak mengubah schema database.
- Semua baris Excel diproses, termasuk brand yang namanya berulang.
- Nomor telepon dan alamat yang tidak tersedia diisi placeholder.
- Foto dan sertifikat Google Drive disimpan sebagai URL eksternal.
- Import ulang akan melewati baris yang sudah cocok berdasarkan kombinasi data utama.
"""

from pathlib import Path
from urllib.parse import urlparse

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from openpyxl import load_workbook

from apps.businesses.models import Business, BusinessCategory, BusinessImage


HEADER_OWNER = "Nama Anggota"
HEADER_DIVISION = "Divisi"
HEADER_BRAND = "Nama Usaha / Brand"
HEADER_PRODUCT = "Jenis Usaha / Produk Utama"
HEADER_DISTRICT = "Wilayah / Kecamatan"
HEADER_AGE = "Lama Usaha Berdiri"
HEADER_SOCIAL = "Media Sosial"
HEADER_LEGALITY = "Legalitas (Sertifikat Halal, NIB, PIRT, BPOM)"
HEADER_CERTIFICATE = "Upload Sertifikat (Upload salah satu saja)"
HEADER_PHOTO = "Foto Usaha"
HEADER_DESCRIPTION = (
    "Jelaskan secara singkat mengenai usaha anda "
    "(Contoh: menjual nasi katsu, chicken karage, dsb)"
)

# Normalisasi ejaan yang jelas merujuk ke kecamatan yang tersedia.
DISTRICT_ALIASES = {
    "solokan jeruk": "Solokan Jeruk",
    "cileunyi": "Cileunyi",
    "cilenyi": "Cileunyi",
    "kecamatan cileunyi": "Cileunyi",
    "dayeuhkolot": "Dayeuhkolot",
    "dayruhkolot": "Dayeuhkolot",
    "desa sukapura kecamatan dayeuhkolot": "Dayeuhkolot",
    "katapang": "Katapang",
    "katapanv": "Katapang",
    "regional katapang": "Katapang",
    "bandung selatan katapang": "Katapang",
    "banjaran": "Banjaran",
    "tarajusari - banjaran": "Banjaran",
    "bojongsoang": "Bojongsoang",
    "baleendah": "Baleendah",
    "bale endah": "Baleendah",
    "margahayu": "Margahayu",
    "rancaekek": "Rancaekek",
    "arjasari": "Arjasari",
    "ibun": "Ibun",
    "soreang": "Soreang",
    "wangisagara /majalaya": "Majalaya",
    "kabupaten bandung / solokan jeruk": "Solokan Jeruk",
}

def clean(value):
    if value is None:
        return ""
    return " ".join(str(value).strip().split())

def normalize_district(raw_value):
    raw = clean(raw_value)
    key = raw.casefold()
    if key in DISTRICT_ALIASES:
        return DISTRICT_ALIASES[key]
    # Untuk isian yang berisi nama kecamatan bersama keterangan tambahan,
    # ambil kecamatan yang dikenali tanpa mengarang lokasi.
    known = [
        "Katapang", "Bojongsoang", "Cileunyi", "Banjaran", "Soreang",
        "Solokan Jeruk", "Cimaung", "Arjasari", "Majalaya", "Baleendah",
        "Ciwidey", "Dayeuhkolot", "Margahayu", "Rancaekek", "Paseh", "Ibun",
    ]
    for district in known:
        if district.casefold() in key:
            return district
    # Pertahankan nilai sumber agar informasi lokasi tidak hilang.
    return raw[:80] if raw else "Belum tersedia"

def valid_http_url(value):
    value = clean(value)
    if not value:
        return ""
    parsed = urlparse(value)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        return ""
    return value[:500]

class Command(BaseCommand):
    help = "Import dataset anggota PPKM dari Excel ke tabel Business."

    def add_arguments(self, parser):
        parser.add_argument("excel_file", type=str, help="Path file .xlsx")
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Simulasi import tanpa menyimpan ke database.",
        )
        parser.add_argument(
            "--force",
            action="store_true",
            help="Import ulang semua baris, termasuk yang sudah pernah diimport.",
        )

    def handle(self, *args, **options):
        file_path = Path(options["excel_file"]).expanduser()
        dry_run = options["dry_run"]
        force = options["force"]

        if not file_path.is_file():
            raise CommandError(f"File tidak ditemukan: {file_path}")
        if file_path.suffix.lower() != ".xlsx":
            raise CommandError("File harus berformat .xlsx")

        try:
            workbook = load_workbook(file_path, data_only=True, read_only=True)
        except Exception as exc:
            raise CommandError(f"Gagal membaca file Excel: {exc}")

        worksheet = workbook["Form Responses 1"] if "Form Responses 1" in workbook.sheetnames else workbook.active
        headers = [clean(cell) for cell in next(worksheet.iter_rows(min_row=1, max_row=1, values_only=True))]
        required_headers = [
            HEADER_OWNER, HEADER_DIVISION, HEADER_BRAND, HEADER_PRODUCT,
            HEADER_DISTRICT, HEADER_AGE, HEADER_SOCIAL, HEADER_LEGALITY,
            HEADER_CERTIFICATE, HEADER_PHOTO, HEADER_DESCRIPTION,
        ]
        missing = [header for header in required_headers if header not in headers]
        if missing:
            raise CommandError("Kolom Excel tidak ditemukan: " + ", ".join(missing))

        column = {name: headers.index(name) for name in required_headers}
        created = 0
        skipped = 0
        errors = []

        rows = list(worksheet.iter_rows(min_row=2, values_only=True))
        self.stdout.write(f"Sheet: {worksheet.title} | Baris data: {len(rows)}")
        if dry_run:
            self.stdout.write(self.style.WARNING("MODE DRY-RUN: tidak ada data yang disimpan."))

        try:
            with transaction.atomic():
                for excel_row, row in enumerate(rows, start=2):
                    def val(header):
                        idx = column[header]
                        return clean(row[idx] if idx < len(row) else "")

                    owner = val(HEADER_OWNER)[:150]
                    division = val(HEADER_DIVISION).title()
                    brand = val(HEADER_BRAND)[:150]
                    product = val(HEADER_PRODUCT)[:200]
                    district_raw = val(HEADER_DISTRICT)
                    district = normalize_district(district_raw)
                    age = val(HEADER_AGE)[:50] or "Belum tersedia"
                    social = val(HEADER_SOCIAL)[:150]
                    legality = val(HEADER_LEGALITY) or "Belum tersedia"
                    photo_url = valid_http_url(val(HEADER_PHOTO))
                    certificate_url = valid_http_url(val(HEADER_CERTIFICATE))
                    description = val(HEADER_DESCRIPTION)

                    if not all([owner, division, brand]):
                        errors.append(f"Baris {excel_row}: nama anggota, divisi, atau brand kosong.")
                        continue
                    if not photo_url:
                        errors.append(f"Baris {excel_row}: URL foto usaha kosong/tidak valid.")
                        continue

                    category, _ = BusinessCategory.objects.get_or_create(name=division)

                    # Phone/address wajib pada model, tetapi tidak tersedia di form.
                    phone_placeholder = "Belum tersedia"
                    address_placeholder = (
                        f"Belum tersedia (wilayah/kecamatan: {district_raw or 'Belum tersedia'})"
                    )

                    # Simpan status legalitas pada deskripsi karena model Business
                    # belum memiliki field khusus status legalitas.
                    full_description = (
                        f"{description}\n\nStatus legalitas berdasarkan formulir: {legality}"
                    ).strip()

                    # Hindari duplikasi saat command dijalankan ulang. Baris dengan
                    # brand sama tetapi foto/deskripsi berbeda tetap diimport.
                    already_exists = Business.objects.filter(
                        owner_name=owner,
                        brand_name=brand,
                        product_type=product,
                        logo_url=photo_url,
                        description=full_description,
                    ).exists()

                    if already_exists and not force:
                        skipped += 1
                        continue

                    if not dry_run:
                        business = Business(
                            owner_name=owner,
                            phone_number=phone_placeholder,
                            business_address=address_placeholder,
                            brand_name=brand,
                            category=category,
                            business_age=age,
                            social_media=social,
                            logo_url=photo_url,
                            description=full_description,
                            product_type=product,
                            district=district,
                            is_published=True,
                        )
                        business.save()

                        if certificate_url:
                            BusinessImage.objects.create(
                                business=business,
                                image_url=certificate_url,
                                caption=f"Sertifikat/legalitas - {legality}"[:150],
                                image_type="certificate",
                            )
                    created += 1

                if dry_run:
                    # Batalkan seluruh perubahan simulasi, termasuk kategori baru.
                    transaction.set_rollback(True)

        except Exception as exc:
            raise CommandError(f"Import dibatalkan karena terjadi error: {exc}")

        workbook.close()
        self.stdout.write("")
        self.stdout.write(self.style.SUCCESS(f"Baris siap/berhasil diimport: {created}"))
        self.stdout.write(f"Baris dilewati karena sudah ada: {skipped}")
        self.stdout.write(f"Baris bermasalah: {len(errors)}")
        for error in errors[:30]:
            self.stdout.write(self.style.ERROR(error))
        if len(errors) > 30:
            self.stdout.write(self.style.ERROR(f"... dan {len(errors) - 30} error lainnya."))

        if dry_run:
            self.stdout.write(self.style.WARNING("Dry-run selesai. Database tidak berubah."))
        else:
            self.stdout.write(self.style.SUCCESS("Proses import selesai."))
