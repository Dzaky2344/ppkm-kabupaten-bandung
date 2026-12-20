from django.db import models
from django.utils.text import slugify

class BusinessCategory(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name="Nama Kategori")
    slug = models.SlugField(max_length=120, unique=True, blank=True)

    class Meta:
        verbose_name = "Kategori Usaha"
        verbose_name_plural = "Kategori Usaha"
        ordering = ['name']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Business(models.Model):
    DISTRICT_CHOICES = [
        ('Katapang', 'Katapang'),
        ('Bojongsoang', 'Bojongsoang'),
        ('Cileunyi', 'Cileunyi'),
        ('Banjaran', 'Banjaran'),
        ('Soreang', 'Soreang'),
        ('Solokan Jeruk', 'Solokan Jeruk'),
        ('Cimaung', 'Cimaung'),
        ('Arjasari', 'Arjasari'),
        ('Majalaya', 'Majalaya'),
        ('Baleendah', 'Baleendah'),
        ('Ciwidey', 'Ciwidey'),
        ('Dayeuhkolot', 'Dayeuhkolot'),
        ('Margahayu', 'Margahayu'),
        ('Rancaekek', 'Rancaekek'),
        ('Paseh', 'Paseh'),
        ('Ibun', 'Ibun'),
    ]

    owner_name = models.CharField(max_length=150, verbose_name="Nama Pemilik")
    phone_number = models.CharField(max_length=30, verbose_name="Nomor Telepon (Internal Pengurus)")
    business_address = models.TextField(verbose_name="Alamat Usaha")
    brand_name = models.CharField(max_length=150, verbose_name="Nama Brand")
    slug = models.SlugField(max_length=180, unique=True, blank=True)
    category = models.ForeignKey(
        BusinessCategory,
        on_delete=models.PROTECT,
        related_name='businesses',
        verbose_name="Kategori Usaha"
    )
    business_age = models.CharField(max_length=50, verbose_name="Lama Usaha", default="1 Tahun")
    social_media = models.CharField(max_length=150, blank=True, verbose_name="Username Instagram / URL")
    tiktok_username = models.CharField(max_length=150, blank=True, verbose_name="Username TikTok")
    logo = models.ImageField(upload_to='logos/', blank=True, null=True, verbose_name="Logo / Foto Profil Usaha")
    logo_url = models.URLField(max_length=500, blank=True, verbose_name="URL Logo Eksternal (Cadangan)")
    nib_image = models.ImageField(upload_to='legalitas/', blank=True, null=True, verbose_name="Surat NIB (PNG)")
    halal_image = models.ImageField(upload_to='legalitas/', blank=True, null=True, verbose_name="Surat Halal (PNG)")
    pirt_image = models.ImageField(upload_to='legalitas/', blank=True, null=True, verbose_name="Surat PIRT (PNG)")
    haki_image = models.ImageField(upload_to='legalitas/', blank=True, null=True, verbose_name="Surat HAKI (PNG)")
    description = models.TextField(blank=True, verbose_name="Deskripsi Usaha")
    product_type = models.CharField(max_length=200, blank=True, verbose_name="Jenis / Varian Produk")
    district = models.CharField(max_length=80, choices=DISTRICT_CHOICES, default='Soreang', verbose_name="Kecamatan")
    is_profile_complete = models.BooleanField(default=False, verbose_name="Status Profil Lengkap")
    is_published = models.BooleanField(default=True, verbose_name="Tampilkan di Direktori Publik")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Terdaftar Sejak")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Pembaruan Terakhir")

    class Meta:
        verbose_name = "Data Usaha Anggota"
        verbose_name_plural = "Data Usaha Anggota"
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.brand_name) or 'usaha'
            slug = base_slug
            counter = 1
            while Business.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug
        
        # Check profile completion
        self.is_profile_complete = self.check_completion()
        super().save(*args, **kwargs)

    def check_completion(self):
        # A profile is complete when brand, owner, category, description, product_type, address and social media are filled
        has_desc = bool(self.description and len(self.description.strip()) > 15)
        has_prod = bool(self.product_type and len(self.product_type.strip()) > 3)
        has_contact = bool(self.social_media or self.tiktok_username or self.phone_number)
        has_address = bool(self.business_address and len(self.business_address.strip()) > 5)
        has_image = bool(self.logo or self.logo_url)
        return has_desc and has_prod and has_contact and has_address and has_image

    @property
    def completion_percentage(self):
        score = 0
        if self.brand_name: score += 20
        if self.owner_name and self.phone_number: score += 20
        if self.description: score += 20
        if self.product_type: score += 15
        if self.logo or self.logo_url: score += 15
        if self.images.exists(): score += 10
        return min(score, 100)

    @property
    def get_image_url(self):
        if self.logo and hasattr(self.logo, 'url'):
            return self.logo.url
        if self.logo_url:
            return self.logo_url
        # Fallback category image
        if self.category and self.category.name == 'Kuliner':
            return "https://images.unsplash.com/photo-1555507036-ab1f4038808a?auto=format&fit=crop&w=800&q=80"
        elif self.category and self.category.name == 'Fashion':
            return "https://images.unsplash.com/photo-1610030469983-98e550d6193c?auto=format&fit=crop&w=800&q=80"
        return "https://images.unsplash.com/photo-1590736969955-71cc94801759?auto=format&fit=crop&w=800&q=80"

    @property
    def product_list(self):
        if not self.product_type:
            return []
        if ',' in self.product_type:
            return [p.strip() for p in self.product_type.split(',') if p.strip()]
        return [self.product_type.strip()]

    @staticmethod
    def _extract_social_username(raw_value, domain):
        val = (raw_value or '').strip()
        if not val:
            return ''
        lower_val = val.lower()
        domain_marker = f"{domain}/"
        if domain_marker in lower_val:
            idx = lower_val.index(domain_marker) + len(domain_marker)
            val = val[idx:].split('?', 1)[0].split('#', 1)[0].strip('/')
            if val:
                val = val.split('/', 1)[0]
        return val.lstrip('@').strip('/')

    @property
    def instagram_handle(self):
        username = self._extract_social_username(self.social_media, 'instagram.com')
        return f"@{username}" if username else ''

    @property
    def instagram_url(self):
        val = (self.social_media or '').strip()
        username = self._extract_social_username(val, 'instagram.com')
        if not username:
            return ''
        if val.startswith(('http://', 'https://')):
            return val
        return f"https://instagram.com/{username}"

    @property
    def tiktok_handle(self):
        username = self._extract_social_username(self.tiktok_username, 'tiktok.com')
        return f"@{username}" if username else ''

    @property
    def tiktok_url(self):
        val = (self.tiktok_username or '').strip()
        username = self._extract_social_username(val, 'tiktok.com')
        if not username:
            return ''
        if val.startswith(('http://', 'https://')):
            return val
        return f"https://www.tiktok.com/@{username}"

    @property
    def whatsapp_display(self):
        return (self.phone_number or '').strip()

    @property
    def whatsapp_url(self):
        raw = (self.phone_number or '').strip()
        digits = ''.join(ch for ch in raw if ch.isdigit())
        if not digits:
            return ''
        if digits.startswith('0'):
            digits = '62' + digits[1:]
        elif not digits.startswith('62'):
            digits = '62' + digits
        return f"https://wa.me/{digits}"

    @property
    def product_photos(self):
        return self.images.all()[:5]

    @property
    def legalitas_items(self):
        return [
            {'key': 'nib', 'field_name': 'nib_image', 'label': 'NIB', 'full_label': 'Nomor Induk Berusaha (NIB)', 'file': self.nib_image},
            {'key': 'halal', 'field_name': 'halal_image', 'label': 'Surat Halal', 'full_label': 'Sertifikat Halal', 'file': self.halal_image},
            {'key': 'pirt', 'field_name': 'pirt_image', 'label': 'PIRT', 'full_label': 'Izin Edar P-IRT', 'file': self.pirt_image},
            {'key': 'haki', 'field_name': 'haki_image', 'label': 'HAKI', 'full_label': 'Sertifikat HAKI / Merek', 'file': self.haki_image},
        ]

    @property
    def legalitas_uploaded_count(self):
        return sum(1 for item in self.legalitas_items if item['file'])

    @property
    def initials(self):
        words = self.brand_name.split()
        if len(words) >= 2:
            return f"{words[0][0]}{words[1][0]}".upper()
        return self.brand_name[:2].upper() if self.brand_name else "P"

    def __str__(self):
        return f"{self.brand_name} ({self.owner_name}) - {self.category.name if self.category else '-'}"


class BusinessImage(models.Model):
    IMAGE_TYPE_CHOICES = [
        ('product', 'Foto Produk'),
        ('showcase', 'Showcase Showcase'),
        ('certificate', 'Sertifikat / Legalitas'),
    ]

    business = models.ForeignKey(
        Business,
        on_delete=models.CASCADE,
        related_name='images',
        verbose_name="Usaha"
    )
    image = models.ImageField(upload_to='products/', blank=True, null=True, verbose_name="File Gambar")
    image_url = models.URLField(max_length=500, blank=True, verbose_name="URL Gambar Eksternal")
    caption = models.CharField(max_length=150, blank=True, verbose_name="Keterangan Foto")
    image_type = models.CharField(max_length=30, choices=IMAGE_TYPE_CHOICES, default='product', verbose_name="Tipe Foto")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Foto Produk Usaha"
        verbose_name_plural = "Foto Produk Usaha"
        ordering = ['-created_at']

    @property
    def url(self):
        if self.image and hasattr(self.image, 'url'):
            return self.image.url
        return self.image_url

    def __str__(self):
        return f"Foto {self.business.brand_name} ({self.get_image_type_display()})"
