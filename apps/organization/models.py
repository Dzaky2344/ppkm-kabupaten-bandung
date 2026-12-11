from django.db import models

class CompanyProfile(models.Model):
    title = models.CharField(max_length=150, default="PPKM Kabupaten Bandung")
    tagline = models.CharField(
        max_length=250, 
        default="Tumbuh bersama, menguatkan usaha lokal.",
        verbose_name="Tagline Utama"
    )
    hero_description = models.TextField(
        default="Wadah kebersamaan pelaku usaha Kabupaten Bandung untuk tumbuh dan berkolaborasi secara mandiri, berdaya saing, dan berkelanjutan.",
        verbose_name="Deskripsi Hero"
    )
    background = models.TextField(
        verbose_name="Latar Belakang Organisasi",
        default="PPKM (Perkumpulan Pengusaha Karsa Mandiri) Kabupaten Bandung dibentuk atas inisiatif wirausaha lokal lintas sektor (kuliner, kriya, fashion) di Kabupaten Bandung yang berkomitmen saling menguatkan kapasitas bisnis, mendampingi legalitas usaha, memperluas jejaring pasar, dan bersinergi dengan pemerintah daerah maupun institusi pendidikan."
    )
    description = models.TextField(
        verbose_name="Tentang PPKM",
        default="Sebagai asosiasi wirausaha daerah yang inklusif, PPKM membina puluhan pengusaha mikro, kecil, dan menengah agar mandiri serta berdaya saing tinggi. Kami meyakini bahwa kekuatan ekonomi lokal berpijak pada kemandirian dan kolaborasi antar-pelaku usaha."
    )
    vision = models.TextField(
        verbose_name="Visi",
        default="Menjadikan wirausaha mandiri Kabupaten Bandung berdaya saing tinggi, berkarakter unggul, dan menjadi pilar kebangkitan ekonomi daerah yang berkelanjutan."
    )
    mission = models.TextField(
        verbose_name="Misi",
        default="1. Mendorong standarisasi mutu dan kepatuhan perizinan usaha (NIB, P-IRT, Halal, HAKI).\n2. Membuka akses perluasan pasar digital dan jejaring kemitraan strategis nasional.\n3. Menyelenggarakan pelatihan keterampilan manajemen, branding, dan literasi keuangan berkala.\n4. Membangun solidaritas dan ekosistem rantai pasok gotong royong antar-anggota."
    )
    address = models.CharField(
        max_length=250, 
        default="Komplek Perkantoran Pemkab Bandung, Jl. Raya Soreang Km. 17, Soreang, Kabupaten Bandung",
        verbose_name="Alamat Sekretariat"
    )
    email = models.EmailField(default="sekretariat@ppkm-bandungkab.id")
    phone = models.CharField(max_length=50, default="+62 812-2100-3344")
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Profil Organisasi PPKM"
        verbose_name_plural = "Profil Organisasi PPKM"

    def __str__(self):
        return self.title


class OrganizationMember(models.Model):
    name = models.CharField(max_length=150, verbose_name="Nama Pengurus")
    position = models.CharField(max_length=120, verbose_name="Jabatan di PPKM")
    photograph = models.ImageField(upload_to='members/', blank=True, null=True, verbose_name="Foto Profil")
    photograph_url = models.URLField(max_length=500, blank=True, verbose_name="URL Foto Profil Eksternal")
    bio = models.TextField(blank=True, verbose_name="Kutipan / Profil Singkat")
    display_order = models.PositiveIntegerField(default=0, verbose_name="Urutan Tampilan")

    class Meta:
        verbose_name = "Pengurus PPKM"
        verbose_name_plural = "Susunan Pengurus PPKM"
        ordering = ['display_order', 'id']

    @property
    def get_photograph_url(self):
        if self.photograph and hasattr(self.photograph, 'url'):
            return self.photograph.url
        if self.photograph_url:
            return self.photograph_url
        return "https://images.unsplash.com/photo-1573496359142-b8d87734a5a2?auto=format&fit=crop&w=600&q=80"

    @property
    def initials(self):
        words = self.name.split()
        if len(words) >= 2:
            return f"{words[0][0]}{words[1][0]}".upper()
        return self.name[:2].upper() if self.name else "P"

    def __str__(self):
        return f"{self.name} - {self.position}"
