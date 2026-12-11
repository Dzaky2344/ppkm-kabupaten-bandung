import datetime
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from apps.businesses.models import BusinessCategory, Business, BusinessImage
from apps.activities.models import Activity
from apps.organization.models import CompanyProfile, OrganizationMember

class Command(BaseCommand):
    help = "Seed database with initial PPKM Kabupaten Bandung data matching the prototype"

    def handle(self, *args, **options):
        self.stdout.write("Memulai seeding data PPKM Kabupaten Bandung...")

        # 1. Superuser & Admin Pengurus
        if not User.objects.filter(username="admin").exists():
            admin_user = User.objects.create_superuser(
                username="admin",
                email="pengurus@ppkm-bandungkab.id",
                password="admin123",
                first_name="Dewi",
                last_name="Kaniawati"
            )
            self.stdout.write(self.style.SUCCESS("User admin dibuat: pengurus@ppkm-bandungkab.id / admin123"))
        else:
            admin_user = User.objects.get(username="admin")
            admin_user.set_password("admin123")
            admin_user.save()

        xyz_user, created = User.objects.get_or_create(
            username="xyz",
            defaults={
                "email": "xyz@gmail.com",
                "first_name": "Pengurus",
                "last_name": "PPKM",
                "is_staff": True,
                "is_superuser": True,
            }
        )
        xyz_user.email = "xyz@gmail.com"
        xyz_user.is_staff = True
        xyz_user.is_superuser = True
        xyz_user.set_password("xyz")
        xyz_user.save()
        self.stdout.write(self.style.SUCCESS("User pengurus siap: xyz@gmail.com / xyz"))

        # 2. Business Categories (Kuliner, Craft, Fashion)
        cat_kuliner, _ = BusinessCategory.objects.get_or_create(name="Kuliner", defaults={"slug": "kuliner"})
        cat_craft, _ = BusinessCategory.objects.get_or_create(name="Craft", defaults={"slug": "craft"})
        cat_fashion, _ = BusinessCategory.objects.get_or_create(name="Fashion", defaults={"slug": "fashion"})

        # 3. Company Profile
        profile, _ = CompanyProfile.objects.get_or_create(
            id=1,
            defaults={
                "title": "PPKM Kabupaten Bandung",
                "tagline": "Tumbuh bersama, menguatkan usaha lokal.",
                "hero_description": "Wadah kebersamaan pelaku usaha Kabupaten Bandung untuk tumbuh dan berkolaborasi secara mandiri, berdaya saing, dan berkelanjutan.",
                "background": "Perkumpulan Pengusaha Karsa Mandiri (PPKM) Kabupaten Bandung didirikan sebagai gerakan gotong royong para wirausaha dan pengrajin lokal untuk meretas berbagai tantangan legalitas, modernisasi produk, serta akses pasar. Dengan semangat Priangan yang ramah dan ulet, PPKM kini menaungi puluhan brand lokal aktif dari berbagai kecamatan di Kabupaten Bandung.",
                "description": "PPKM bertekad menghadirkan wadah terpercaya yang memfasilitasi pendampingan legalitas izin usaha (NIB, PIRT, Halal, HAKI), peningkatan literasi digital pemasaran, kurasi produk ke jejaring pasar modern, serta kemitraan riset inovatif dengan perguruan tinggi terkemuka di Jawa Barat.",
                "vision": "Menjadikan wirausaha mandiri Kabupaten Bandung berdaya saing tinggi, berkarakter unggul, dan menjadi pilar kebangkitan ekonomi daerah yang berkelanjutan.",
                "mission": "1. Memfasilitasi 100% kepatuhan izin edar dan sertifikasi legalitas usaha (NIB, Sertifikasi Halal LPPOM MUI, BPOM, dan pendaftaran HAKI).\n2. Mengakselerasi transformasi digital wirausaha melalui pelatihan fotografi produk, live selling media sosial, dan platform katalog terpadu.\n3. Membangun kerjasama strategis triple-helix antara komunitas wirausaha, akademisi perguruan tinggi, perbankan, dan pemerintah daerah.\n4. Memperkuat rantai pasok gotong royong dan akses etalase pameran bergengsi tingkat regional maupun nasional.",
                "address": "Komplek Perkantoran Pemkab Bandung, Jl. Raya Soreang Km. 17, Soreang, Kabupaten Bandung",
                "email": "sekretariat@ppkm-bandungkab.id",
                "phone": "+62 812-2100-3344"
            }
        )

        # 4. Organization Members
        members_data = [
            {
                "name": "Dewi Kaniawati, S.E.",
                "position": "Ketua Umum PPKM",
                "photograph_url": "https://images.unsplash.com/photo-1573496359142-b8d87734a5a2?auto=format&fit=crop&w=600&q=80",
                "bio": "Pengusaha kuliner dan penggerak UMKM mandiri Kabupaten Bandung yang berpengalaman dalam pembinaan wirausaha ke ritel modern.",
                "display_order": 1
            },
            {
                "name": "Nur Hidayat, M.M.",
                "position": "Sekretaris Jenderal",
                "photograph_url": "https://images.unsplash.com/photo-1560250097-0b93528c311a?auto=format&fit=crop&w=600&q=80",
                "bio": "Mengawal tata kelola administrasi organisasi serta perumusan fasilitasi program sertifikasi halal dan NIB anggota.",
                "display_order": 2
            },
            {
                "name": "Dede Nuryana, S.Ak.",
                "position": "Bendahara & Keuangan",
                "photograph_url": "https://images.unsplash.com/photo-1519085360753-af0119f7cbe7?auto=format&fit=crop&w=600&q=80",
                "bio": "Pakar akuntansi UMKM yang mengawal akuntabilitas keuangan organisasi serta membimbing pencatatan arus kas anggota.",
                "display_order": 3
            },
            {
                "name": "Siti Khalipah, S.Ds.",
                "position": "Divisi Pemberdayaan & Kerjasama",
                "photograph_url": "https://images.unsplash.com/photo-1580489944761-15a19d654956?auto=format&fit=crop&w=600&q=80",
                "bio": "Desainer produk & kurator kriya yang menghubungkan wirausaha Kabupaten Bandung dengan kampus dan pameran ekspor.",
                "display_order": 4
            }
        ]

        for m in members_data:
            OrganizationMember.objects.update_or_create(
                name=m["name"],
                defaults=m
            )

        # 5. Activities
        activities_data = [
            {
                "title": "Pelatihan PPKM – Telkom University Bandung",
                "slug": "pelatihan-ppkm-telkom-university",
                "date": datetime.date(2024, 10, 14),
                "location": "Auditorium Gedung Damar, Telkom University, Dayeuhkolot",
                "partner": "Fakultas Komunikasi dan Desain Telkom University",
                "attendees_count": 42,
                "thumbnail_url": "https://images.unsplash.com/photo-1531482615713-2afd69097998?auto=format&fit=crop&w=900&q=80",
                "description": "Program pelatihan intensif bertajuk 'Optimalisasi Konten Digital dan Live Selling untuk UMKM' yang diselenggarakan bersama Telkom University. Para pelaku usaha dilatih membuat visual promosi profesional bermodal smartphone serta teknik negosiasi dan kurasi produk di platform e-commerce.",
                "is_published": True
            },
            {
                "title": "Company Profile Competition",
                "slug": "company-profile-competition",
                "date": datetime.date(2024, 8, 28),
                "location": "Gedung Moh. Toha, Komplek Pemkab Bandung, Soreang",
                "partner": "Dinas Perdagangan dan Perindustrian (Disperindag) Kab. Bandung",
                "attendees_count": 85,
                "thumbnail_url": "https://images.unsplash.com/photo-1475721027785-f74eccf877e2?auto=format&fit=crop&w=900&q=80",
                "description": "Ajang kompetisi presentasi dan penyusunan profil bisnis bagi wirausaha anggota PPKM. Sebanyak 15 finalis memaparkan keunikan model bisnis, rencana ekspansi kapasitas, dan portofolio produk di hadapan dewan kurator perbankan dan akselerator bisnis.",
                "is_published": True
            },
            {
                "title": "Workshop dan Penandatanganan MOA PPKM Bersama UNIBI",
                "slug": "workshop-moa-ppkm-unibi",
                "date": datetime.date(2024, 7, 19),
                "location": "Aula Universitas Informatika dan Bisnis Indonesia (UNIBI)",
                "partner": "Universitas Informatika dan Bisnis Indonesia (UNIBI)",
                "attendees_count": 55,
                "thumbnail_url": "https://images.unsplash.com/photo-1524178232363-1fb2b075b655?auto=format&fit=crop&w=900&q=80",
                "description": "Penandatanganan Memorandum of Agreement (MoA) kerjasama jangka panjang program inkubasi wirausaha: pendampingan laboratorium pangan, sertifikasi Halal LPPOM MUI, pengujian masa kedaluwarsa kemasan, serta program magang mahasiswa di unit-unit usaha PPKM.",
                "is_published": True
            }
        ]

        for act in activities_data:
            Activity.objects.update_or_create(
                slug=act["slug"],
                defaults=act
            )

        # 6. Businesses: Exactly 36 records (27 Kuliner, 4 Craft, 5 Fashion)
        # Clear existing businesses for fresh seeding
        Business.objects.all().delete()

        # Kuliner: 27 Businesses
        kuliner_businesses = [
            ("Lanoix", "Fathia Nurfadilah", "Katapang", "2 Tahun", "081223456781", "@lanoix.patisserie", "Artisan bakery dan viennoiserie dengan mentega murni Prancis dipadu bahan lokal pilihan Katapang.", "Butter Croissant, Pain au Chocolat, Cinnamon Roll, Sourdough", "https://images.unsplash.com/photo-1555507036-ab1f4038808a?auto=format&fit=crop&w=800&q=80"),
            ("Lashitam", "Hendra Gunawan", "Bojongsoang", "3 Tahun", "081398765432", "@lashitam.coffee", "Roastery kopi spesialis biji arabika asli pegunungan Puntang & Ciwidey proses madu alami.", "Single Origin Puntang Honey, Cold Brew, Drip Bag Box, Espresso Blend", "https://images.unsplash.com/photo-1501339847302-ac426a4a7cbb?auto=format&fit=crop&w=800&q=80"),
            ("Alpitan Endoluta", "Teh Gina", "Katapang", "1.5 Tahun", "082112349911", "@alpitan.endoluta", "Olahan alpukat kocok mentega kental dengan limpahan topping keju serut dan susu cokelat legendaris.", "Alpukat Kocok Keju, Smoothies Alpukat Durian, Dessert Box Alpukat", "https://images.unsplash.com/photo-1528825871115-3581a5387919?auto=format&fit=crop&w=800&q=80"),
            ("Dapoer Ummiyaa", "Ummi Yaya", "Bojongsoang", "4 Tahun", "085622114455", "@dapoerummiyaa", "Masakan rumahan siap santap kemasan kaleng dan pouch steril steril tahan suhu ruang tanpa pengawet buatan.", "Ayam Ungkep Bumbu Kuning, Sambal Bawang Cumi, Empal Gentong Kemasan", "https://images.unsplash.com/photo-1546069901-ba9599a7e63c?auto=format&fit=crop&w=800&q=80"),
            ("Milan Food Bandung", "Mila Herlina", "Cileunyi", "2 Tahun", "087812998822", "@milanfood.bdg", "Spesialis dimsum ayam udang premium ukuran jumbo dengan tekstur padat kenyal dan saus asam manis khas.", "Dimsum Mentai Mozarella, Siomay Udang Keju, Hakau Kukus, Dimsum Nori", "https://images.unsplash.com/photo-1496116218417-1a781b1c416c?auto=format&fit=crop&w=800&q=80"),
            ("Dans Snack", "Dani Ramdani", "Cileunyi", "3 Tahun", "082119992341", "@dans.snackbandung", "Camilan tradisional gurih pedas basreng stik daun jeruk dan keripik tempe kedelai murni renyah.", "Basreng Pedas Daun Jeruk, Keripik Tempe Renyah, Gurilem Gurih, Makaroni", "https://images.unsplash.com/photo-1599490659213-e2b9527bd087?auto=format&fit=crop&w=800&q=80"),
            ("Meurudeuy", "Kang Iqbal", "Banjaran", "2.5 Tahun", "081299882211", "@meurudeuy.snack", "Pusat olahan sale pisang ambon gulung krispi dan keripik singkong gurih khas lereng Banjaran.", "Sale Pisang Basah, Sale Gulung Krispi Cokelat, Keripik Singkong Balado", "https://images.unsplash.com/photo-1509440159596-0249088772ff?auto=format&fit=crop&w=800&q=80"),
            ("Mojila", "Rina Rahmawati", "Solokan Jeruk", "1 Tahun", "087722113344", "@mojila.drink", "Minuman mocktail sirup herbal jeruk nipis dan rempah bunga telang seduh dingin menyegarkan.", "Mojila Blue Telang, Mojila Jahe Lemon, Sirup Rempah Tradisional", "https://images.unsplash.com/photo-1513558161293-cdaf765ed2fd?auto=format&fit=crop&w=800&q=80"),
            ("Intan Snack", "Ibu Intan", "Katapang", "5 Tahun", "081322445566", "@intansnack.official", "Produsen aneka kue kering klasik toples butter wisman dan kacang telur renyah untuk hidangan hari raya.", "Nastar Nanas Keju Lumer, Kastengel Keju Edam, Putri Salju Mete, Sagu Keju", "https://images.unsplash.com/photo-1509440159596-0249088772ff?auto=format&fit=crop&w=800&q=80"),
            ("Mangan", "Asep Suherman", "Bojongsoang", "2 Tahun", "085211990022", "@mangan.catering", "Layanan rice bowl kuliner Nusantara dengan lauk daging sapi asap sei dan sambal matah otentik.", "Rice Bowl Sei Sapi Sambal Matah, Nasi Cumi Cabe Ijo, Nasi Ayam Suwir Pedas", "https://images.unsplash.com/photo-1504674900247-0877df9cc836?auto=format&fit=crop&w=800&q=80"),
            ("Nadzira Cake and Cookies", "Nadzira", "Soreang", "3 Tahun", "082215678901", "@nadziracake.soreang", "Kue bolu gulung lembut selai stroberi Ciwidey segar dan sponge cake moist berbagai rasa.", "Bolu Gulung Stroberi Fresh, Red Velvet Roll, Fudgy Brownies Almond, Chiffon Cake", "https://images.unsplash.com/photo-1606313564200-e75d5e30476c?auto=format&fit=crop&w=800&q=80"),
            ("Kopi Puntang Jaya", "Kang Asep Kurnia", "Cimaung", "4 Tahun", "081320112233", "@kopipuntangjaya", "Single origin arabika pegunungan Puntang yang diproses secara presisi, menghadirkan rasa manis asam seimbang.", "Arabika Anaerob Natural, Puntang Wine Coffee, Green Beans Grade A", "https://images.unsplash.com/photo-1447933601403-0c6688de566e?auto=format&fit=crop&w=800&q=80"),
            ("Madu Murni Al-Barkah", "H. Saepul Rohman", "Banjaran", "6 Tahun", "081299887711", "@madualbarkah.bdg", "Madu hutan mentah murni tanpa pasteurisasi dari nektar bunga liar di kawasan perbukitan Bandung Selatan.", "Madu Randu 500ml, Madu Kaliandra Organik, Sarang Madu Segar 250g", "https://images.unsplash.com/photo-1587049352846-4a222e784d38?auto=format&fit=crop&w=800&q=80"),
            ("Dapur Ny. Imas", "Imas Masitoh", "Katapang", "4.5 Tahun", "081220456123", "@dapurnyimas.katapang", "Rendang daging sapi basah resep legendaris Minang-Sunda dalam kemasan retort pouch tahan lama.", "Rendang Daging Sapi 250g, Sambal Cumi Pete Balado, Dendeng Batokok Balado", "https://images.unsplash.com/photo-1555396273-367ea4eb4db5?auto=format&fit=crop&w=800&q=80"),
            ("Roti Unyil Pasundan", "Yayan Sofyan", "Bojongsoang", "3.5 Tahun", "081909887766", "@rotiunyil.pasundan", "Roti mini tekstur ekstra empuk dengan beragam isian daging sapi cincang, selai nanas, dan keju gurih.", "Box Roti Unyil 20 Pcs, Roti Daging Sapi Lada Hitam, Roti Cokelat Belgia", "https://images.unsplash.com/photo-1509440159596-0249088772ff?auto=format&fit=crop&w=800&q=80"),
            ("Brownies Panggang Soreang", "Winda Kusuma", "Soreang", "2 Tahun", "082215678901", "@brownies.soreang", "Brownies panggang fudgy berkulit renyah dengan lelehan cokelat pekat dan kacang almond gurih.", "Fudgy Brownies Almond Choco, Chewy Cookies Red Velvet, Cheese Cream Brownies", "https://images.unsplash.com/photo-1606313564200-e75d5e30476c?auto=format&fit=crop&w=800&q=80"),
            ("Cireng Salju Pasundan", "Kang Dicky", "Cileunyi", "3 Tahun", "081211223344", "@cirengsalju.bdg", "Cireng beku bertekstur kenyal renyah di luar lembut di dalam dengan cocolan bumbu rujak pedas legit.", "Cireng Salju Bumbu Rujak, Cireng Isi Ayam Suwir Pedas, Cireng Keju Mozarella", "https://images.unsplash.com/photo-1599490659213-e2b9527bd087?auto=format&fit=crop&w=800&q=80"),
            ("Sambal Roa Bandung Selatan", "Ibu Erna", "Katapang", "2 Tahun", "081388776655", "@sambalroa.katapang", "Sambal ikan asap roa berkualitas dengan cabai rawit merah segar dan racikan minyak kelapa harum.", "Sambal Roa Botol 200g, Sambal Bawang Korek, Sambal Teri Kacang Krispi", "https://images.unsplash.com/photo-1546069901-ba9599a7e63c?auto=format&fit=crop&w=800&q=80"),
            ("Sari Jeruk Lemon Ciwidey", "Cecep Hendrawan", "Ciwidey", "4 Tahun", "085712349900", "@lemonciwidey.fresh", "Sari lemon murni hasil perasan lemon California segar kebun Ciwidey tanpa campuran air dan gula.", "Pure Lemon Juice 500ml, Sirup Lemon Jahe Hangat, Lemon Honey Drink", "https://images.unsplash.com/photo-1513558161293-cdaf765ed2fd?auto=format&fit=crop&w=800&q=80"),
            ("Kue Balok Pasundan Lumer", "Mang Ujang", "Soreang", "5 Tahun", "087822119900", "@kuebalok.pasundan", "Kue balok bakar arang dengan bagian tengah lumer cokelat panas bercita rasa manis legit.", "Kue Balok Cokelat Lumer Box 10, Balok Tiramisu, Balok Red Velvet Keju", "https://images.unsplash.com/photo-1509440159596-0249088772ff?auto=format&fit=crop&w=800&q=80"),
            ("Keripik Singkong Barokah", "Ibu Siti Rohmah", "Banjaran", "7 Tahun", "081233445566", "@keripikbarokah.bdg", "Keripik singkong kuning tipis renyah dengan taburan bumbu balado basah daun jeruk.", "Keripik Singkong Balado Level 1-5, Keripik Singkong Original Bawang", "https://images.unsplash.com/photo-1599490659213-e2b9527bd087?auto=format&fit=crop&w=800&q=80"),
            ("Siomay Ikan Tenggiri Priangan", "Pak H. Maman", "Bojongsoang", "8 Tahun", "081399881122", "@siomaymaman.priangan", "Siomay dan batagor berbahan 100% daging ikan tenggiri segar dengan saus kacang sangrai kental gurih.", "Paket Siomay Kukus Tenggiri, Batagor Kuah Bumbu Kacang, Tahu Bakso Ikan", "https://images.unsplash.com/photo-1496116218417-1a781b1c416c?auto=format&fit=crop&w=800&q=80"),
            ("Teh Herbal Daun Murbei", "Budi Santoso", "Cimaung", "3 Tahun", "085611223344", "@tehmurbei.cimaung", "Teh celup daun murbei organik berkhasiat melancarkan sirkulasi darah dipanen dari kebun lereng gunung.", "Teh Celup Murbei Box 25, Teh Daun Kelor Herbal, Teh Bunga Rosella Kering", "https://images.unsplash.com/photo-1544787219-7f47ccb76574?auto=format&fit=crop&w=800&q=80"),
            ("Bolu Susu Lembang Cabang Soreang", "Bu Nia", "Soreang", "3 Tahun", "081288772211", "@bolususu.soreang", "Kue bolu susu kukus bertekstur amat lembut dengan custard susu vanila dan parutan keju melimpah.", "Bolu Susu Original Keju, Bolu Susu Cokelat Lumer, Bolu Kukus Kopi Moka", "https://images.unsplash.com/photo-1606313564200-e75d5e30476c?auto=format&fit=crop&w=800&q=80"),
            ("Kopi Luwak Malabar", "Kang Deni", "Pangalengan", "5 Tahun", "081322114477", "@kopiluwak.malabar", "Kopi arabika luwak liar pegunungan Malabar bersertifikasi uji mutu laboratorium dengan aroma kompleks.", "Kopi Luwak Arabika Roasted Beans 100g, Drip Bag Luwak Coffee, Biji Kopi Sangrai", "https://images.unsplash.com/photo-1501339847302-ac426a4a7cbb?auto=format&fit=crop&w=800&q=80"),
            ("Peyek Kacang Renyah Ma Euis", "Ma Euis", "Katapang", "6 Tahun", "082199003344", "@peyek.maeuis", "Rempeyek kacang tanah dan peyek udang rebon tipis garing beraroma daun jeruk wangi.", "Peyek Kacang Tanah Toples 5L, Peyek Rebon Daun Jeruk, Peyek Teri Medan", "https://images.unsplash.com/photo-1599490659213-e2b9527bd087?auto=format&fit=crop&w=800&q=80"),
            ("Yoghurt Buah Segar Ciwidey", "Dokter Hewan Aris", "Ciwidey", "3.5 Tahun", "085788990011", "@yoghurtciwidey.id", "Yoghurt probiotik kental dari susu sapi murni peternakan lokal dengan sari buah stroberi asli.", "Yoghurt Drink Stroberi 250ml, Greek Yoghurt Plain, Yoghurt Blueberry Cup", "https://images.unsplash.com/photo-1488477181946-6428a0291777?auto=format&fit=crop&w=800&q=80"),
        ]

        for brand, owner, dist, age, phone, ig, desc, prods, img in kuliner_businesses:
            b = Business.objects.create(
                brand_name=brand,
                owner_name=owner,
                category=cat_kuliner,
                district=dist,
                business_age=age,
                phone_number=phone,
                social_media=ig,
                description=desc,
                product_type=prods,
                business_address=f"Kecamatan {dist}, Kabupaten Bandung, Jawa Barat",
                logo_url=img,
                is_published=True
            )
            BusinessImage.objects.create(
                business=b,
                image_url=img,
                caption=f"Produk unggulan {brand}",
                image_type="product"
            )

        # Craft / Kriya: 4 Businesses
        craft_businesses = [
            ("Sirahayu", "Sri Rahayu", "Banjaran", "5 Tahun", "085712348899", "@sirahayu.craft", "Kerajinan anyaman bambu tali ramah lingkungan bernilai seni tinggi, mulai dari peralatan makan saji hingga lampu gantung interior.", "Lampu Gantung Anyam Bambu, Set Piring Anyam, Kotak Hampers Eksotik, Tempat Tisu Bambu", "https://images.unsplash.com/photo-1590736969955-71cc94801759?auto=format&fit=crop&w=800&q=80"),
            ("Leathercraft Banjaran", "Rizky Pratama", "Banjaran", "4 Tahun", "081388129034", "@leathercraft_banjaran", "Pengrajin kulit sapi nabati lokal yang memproduksi dompet, sabuk, dan tas tangan berjahit benang lilin manual tahan puluhan tahun.", "Bifold Leather Wallet, Handcrafted Cardholder, Sabuk Kulit Nabati, Strap Jam Tangan Kulit", "https://images.unsplash.com/photo-1524805444758-089113d48a6d?auto=format&fit=crop&w=800&q=80"),
            ("Gerabah Keramik Arjasari", "Cecep Sopian", "Arjasari", "6 Tahun", "087744332211", "@keramikarjasari", "Studio seni keramik tanah liat natural pembakaran tinggi yang memproduksi cangkir kopi estetik, vas bunga rustic, dan piring makan artistik.", "Ceramic Coffee Mug Rustic, Mangkok Keramik Glaze Hijau, Vas Meja Estetik, Piring Saji Artisan", "https://images.unsplash.com/photo-1578749556568-bc2c40e68b61?auto=format&fit=crop&w=800&q=80"),
            ("Kreasi Kayu Pinus Soreang", "Agus Setiawan", "Soreang", "3 Tahun", "081277665544", "@kreasikayu.soreang", "Peralatan dapur dan dekorasi meja makan berbahan kayu pinus dan jati perhutani bersertifikat kelestarian lingkungan.", "Talenan Kayu Estetik, Tempat Pisau Magnetik, Coaster Kayu Ukir Sunda, Rak Bumbu Minimalis", "https://images.unsplash.com/photo-1533090161767-e6ffed986c88?auto=format&fit=crop&w=800&q=80"),
        ]

        for brand, owner, dist, age, phone, ig, desc, prods, img in craft_businesses:
            b = Business.objects.create(
                brand_name=brand,
                owner_name=owner,
                category=cat_craft,
                district=dist,
                business_age=age,
                phone_number=phone,
                social_media=ig,
                description=desc,
                product_type=prods,
                business_address=f"Kecamatan {dist}, Kabupaten Bandung, Jawa Barat",
                logo_url=img,
                is_published=True
            )
            BusinessImage.objects.create(
                business=b,
                image_url=img,
                caption=f"Karya kriya {brand}",
                image_type="product"
            )

        # Fashion: 5 Businesses
        fashion_businesses = [
            ("Batik Ciwaringin Mandiri", "Hj. Elis Mulyani", "Soreang", "6 Tahun", "081234567890", "@batikciwaringin.official", "Pelopor batik tulis dan cap bertema flora pegunungan teh serta ikon kebudayaan Sunda khas Soreang dan Ciwidey bernilai pusaka.", "Kain Batik Motif Daun Teh, Kemeja Sutra Batik Tulis, Outer Etnik Sunda, Scarf Canting Sutra", "https://images.unsplash.com/photo-1610030469983-98e550d6193c?auto=format&fit=crop&w=800&q=80"),
            ("Tenun Majalaya Lestari", "Dedi Sutisna", "Solokan Jeruk", "7 Tahun", "087822456677", "@tenunmajalaya.id", "Melestarikan kekayaan tenun tradisional ATBM (Alat Tenun Bukan Mesin) Majalaya menjadi selendang dan busana ready-to-wear modis.", "Kain Tenun ATBM Motif Garis, Syal Tenun Katun Halus, Rompi Tenun Etnik, Sarung Tenun Premium", "https://images.unsplash.com/photo-1544441893-675973e31985?auto=format&fit=crop&w=800&q=80"),
            ("Rajut Soreang Kreasi", "Nining Yuningsih", "Soreang", "4 Tahun", "085624118822", "@rajutsoreang_kreasi", "Pusat busana rajutan modern yang memproduksi cardigan rajut oversize, sweater wool-blend, dan hijab knit yang adem dan rapi.", "Cardigan Rajut Oversize, Sweater Knit Turtleneck, Vest Rajut Korea, Knit Scarf Wool", "https://images.unsplash.com/photo-1620799140408-edc6dcb6d633?auto=format&fit=crop&w=800&q=80"),
            ("Kebaya Sunda Anggun", "Teh Rina Marlina", "Solokan Jeruk", "5 Tahun", "085211993344", "@kebayasunda.anggun", "Rumah jahit dan desain kebaya tradisional Sunda modern dengan ornamen payet buatan tangan yang anggun untuk pernikahan.", "Kebaya Kutubaru Modifikasi, Kebaya Pengantin Sunda Siger, Outer Organza Bordir, Kain Lilit Rok Plisket", "https://images.unsplash.com/photo-1515372039744-b8f02a3ae446?auto=format&fit=crop&w=800&q=80"),
            ("Hijab Voal Priangan", "Fani Rahmayanti", "Bojongsoang", "3 Tahun", "081299441188", "@voalpriangan.id", "Jilbab segi empat voal ultrafine dengan motif printing eksklusif terinspirasi arsitektur heritage Bandung dan alam Priangan.", "Hijab Voal Ultrafine Motif Priangan, Pashmina Silk Glowing, Hijab Paris Premium", "https://images.unsplash.com/photo-1584917865442-de89df76afd3?auto=format&fit=crop&w=800&q=80")
        ]

        for brand, owner, dist, age, phone, ig, desc, prods, img in fashion_businesses:
            b = Business.objects.create(
                brand_name=brand,
                owner_name=owner,
                category=cat_fashion,
                district=dist,
                business_age=age,
                phone_number=phone,
                social_media=ig,
                description=desc,
                product_type=prods,
                business_address=f"Kecamatan {dist}, Kabupaten Bandung, Jawa Barat",
                logo_url=img,
                is_published=True
            )
            BusinessImage.objects.create(
                business=b,
                image_url=img,
                caption=f"Koleksi fashion {brand}",
                image_type="product"
            )

        total_b = Business.objects.count()
        k_b = Business.objects.filter(category=cat_kuliner).count()
        c_b = Business.objects.filter(category=cat_craft).count()
        f_b = Business.objects.filter(category=cat_fashion).count()

        self.stdout.write(self.style.SUCCESS(f"Seeding berhasil selesai!"))
        self.stdout.write(self.style.SUCCESS(f"Total Usaha: {total_b} (Kuliner: {k_b}, Craft: {c_b}, Fashion: {f_b})"))
        self.stdout.write(self.style.SUCCESS(f"Kegiatan: {Activity.objects.count()} | Pengurus: {OrganizationMember.objects.count()}"))
