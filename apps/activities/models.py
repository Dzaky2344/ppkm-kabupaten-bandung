from django.db import models
from django.utils.text import slugify

class Activity(models.Model):
    title = models.CharField(max_length=250, verbose_name="Judul Kegiatan")
    slug = models.SlugField(max_length=280, unique=True, blank=True)
    date = models.DateField(verbose_name="Tanggal Pelaksanaan")
    location = models.CharField(max_length=200, blank=True, default="Kabupaten Bandung", verbose_name="Lokasi Acara")
    partner = models.CharField(max_length=150, blank=True, verbose_name="Mitra / Kolaborator")
    attendees_count = models.PositiveIntegerField(default=30, verbose_name="Jumlah Peserta")
    thumbnail = models.ImageField(upload_to='activities/', blank=True, null=True, verbose_name="Foto Dokumentasi Utama")
    thumbnail_url = models.URLField(max_length=500, blank=True, verbose_name="URL Thumbnail Eksternal")
    description = models.TextField(verbose_name="Deskripsi & Rangkuman Kegiatan")
    is_published = models.BooleanField(default=True, verbose_name="Publikasikan di Website")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Kegiatan PPKM"
        verbose_name_plural = "Daftar Kegiatan PPKM"
        ordering = ['-date', '-created_at']

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.title) or 'kegiatan'
            slug = base_slug
            counter = 1
            while Activity.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)

    @property
    def get_thumbnail_url(self):
        if self.thumbnail and hasattr(self.thumbnail, 'url'):
            return self.thumbnail.url
        if self.thumbnail_url:
            return self.thumbnail_url
        return "https://images.unsplash.com/photo-1531482615713-2afd69097998?auto=format&fit=crop&w=900&q=80"

    def __str__(self):
        return f"{self.title} ({self.date.strftime('%d %b %Y') if self.date else ''})"
