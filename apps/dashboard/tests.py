import datetime
import io
import shutil
import tempfile
from PIL import Image
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, Client, override_settings
from django.urls import reverse
from django.contrib.auth.models import User
from apps.businesses.models import Business, BusinessCategory, BusinessImage
from apps.activities.models import Activity
from apps.organization.models import CompanyProfile, OrganizationMember

class PPKMFullStackTests(TestCase):
    def setUp(self):
        self.client = Client()

        # Admin User
        self.admin_user = User.objects.create_superuser(
            username='admin',
            email='pengurus@ppkm-bandungkab.id',
            password='adminpassword123'
        )

        # Categories
        self.cat_kuliner = BusinessCategory.objects.create(name='Kuliner', slug='kuliner')
        self.cat_craft = BusinessCategory.objects.create(name='Craft', slug='craft')
        self.cat_fashion = BusinessCategory.objects.create(name='Fashion', slug='fashion')

        # Company Profile
        self.company = CompanyProfile.objects.create(
            title="PPKM Kabupaten Bandung",
            tagline="Tumbuh bersama, menguatkan usaha lokal.",
            background="Latar belakang PPKM",
            description="Deskripsi organisasi",
            vision="Visi PPKM",
            mission="1. Misi Pertama\n2. Misi Kedua",
            address="Soreang",
            email="sekretariat@ppkm-bandungkab.id",
            phone="08123456789"
        )

        # Org Member
        self.member = OrganizationMember.objects.create(
            name="Dewi Kaniawati, S.E.",
            position="Ketua Umum PPKM",
            display_order=1
        )

        # Sample Business
        self.biz = Business.objects.create(
            brand_name="Lanoix",
            owner_name="Fathia",
            category=self.cat_kuliner,
            district="Katapang",
            phone_number="081223456781",
            social_media="@lanoix.patisserie",
            description="Pastry artisan lezat khas Katapang.",
            product_type="Butter Croissant, Pain au Chocolat",
            business_address="Jl. Terusan Kopo No. 142",
            is_published=True
        )

        # Activity
        self.activity = Activity.objects.create(
            title="Pelatihan PPKM Telkom University",
            slug="pelatihan-ppkm-telkom-university",
            date=datetime.date(2024, 10, 14),
            description="Pelatihan konten digital dan live selling.",
            is_published=True
        )

    # 1. Public Routes Tests
    def test_homepage_view(self):
        response = self.client.get(reverse('organization:home'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Tumbuh bersama")
        self.assertContains(response, "menguatkan usaha lokal")
        self.assertContains(response, "Total Usaha Terdaftar")

    def test_directory_view(self):
        response = self.client.get(reverse('businesses:directory'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Temukan usaha lokal Kabupaten Bandung")
        self.assertContains(response, "Lanoix")
        self.assertContains(response, "Fathia")

    def test_category_directory_view(self):
        response = self.client.get(reverse('businesses:category_directory', args=['kuliner']))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Kuliner")
        self.assertContains(response, "Lanoix")

    def test_business_detail_view(self):
        response = self.client.get(reverse('businesses:detail', args=[self.biz.slug]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Lanoix")
        self.assertContains(response, "Fathia")
        self.assertContains(response, "Butter Croissant")
        # WhatsApp is included as part of social media on the business profile
        self.assertContains(response, "081223456781")
        self.assertContains(response, "https://wa.me/6281223456781")

    def test_profile_view(self):
        response = self.client.get(reverse('organization:profile'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Profil PPKM")
        self.assertContains(response, "Dewi Kaniawati, S.E.")
        self.assertContains(response, "Visi PPKM Kabupaten Bandung")

    def test_activities_view(self):
        response = self.client.get(reverse('activities:list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Kegiatan PPKM")
        self.assertContains(response, "Pelatihan PPKM Telkom University")

    def test_activity_detail_view(self):
        response = self.client.get(reverse('activities:detail', args=[self.activity.slug]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Pelatihan PPKM Telkom University")

    # 2. Authentication & Admin Security Tests
    def test_dashboard_unauthenticated_redirects(self):
        response = self.client.get(reverse('dashboard:index'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('/pengurus/login/', response.url)

    def test_login_flow(self):
        # GET login page
        response = self.client.get(reverse('accounts:login'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Masuk Area Pengurus")

        # POST login with correct credentials
        response = self.client.post(reverse('accounts:login'), {
            'email': 'pengurus@ppkm-bandungkab.id',
            'password': 'adminpassword123'
        })
        self.assertRedirects(response, reverse('dashboard:index'))

    def test_admin_dashboard_authenticated(self):
        self.client.login(username='admin', password='adminpassword123')
        response = self.client.get(reverse('dashboard:index'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Selamat datang")
        self.assertContains(response, "Total Usaha")
        self.assertContains(response, "Kecamatan teratas")

    def test_member_crud_flow(self):
        self.client.login(username='admin', password='adminpassword123')

        # 1. Member List
        response = self.client.get(reverse('dashboard:members'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Lanoix")

        # 2. Create Member
        response = self.client.post(reverse('dashboard:member_create'), {
            'brand_name': 'Kopi Puntang Sejahtera',
            'owner_name': 'Kang Dadan',
            'category': self.cat_kuliner.id,
            'district': 'Cimaung',
            'business_age': '3 Tahun',
            'phone_number': '081399887766',
            'social_media': '@kopipuntang.sejahtera',
            'product_type': 'Single Origin Arabica Anaerob',
            'description': 'Kopi kualitas juara lereng Gunung Puntang.',
            'business_address': 'Desa Cimaung RT 01 RW 04, Cimaung',
        })
        self.assertRedirects(response, reverse('dashboard:members'))
        self.assertTrue(Business.objects.filter(brand_name='Kopi Puntang Sejahtera').exists())

        new_biz = Business.objects.get(brand_name='Kopi Puntang Sejahtera')

        # 3. Edit Member
        response = self.client.post(reverse('dashboard:member_edit', args=[new_biz.id]), {
            'brand_name': 'Kopi Puntang Sejahtera Premium',
            'owner_name': 'Kang Dadan Kurnia',
            'category': self.cat_kuliner.id,
            'district': 'Cimaung',
            'business_age': '3 Tahun',
            'phone_number': '081399887766',
            'social_media': '@kopipuntang.sejahtera',
            'product_type': 'Single Origin Arabica Anaerob',
            'description': 'Kopi kualitas juara lereng Gunung Puntang.',
            'business_address': 'Desa Cimaung RT 01 RW 04, Cimaung',
        })
        self.assertRedirects(response, reverse('dashboard:members'))
        new_biz.refresh_from_db()
        self.assertEqual(new_biz.brand_name, 'Kopi Puntang Sejahtera Premium')

        # 4. Delete Member
        response = self.client.post(reverse('dashboard:member_delete', args=[new_biz.id]))
        self.assertRedirects(response, reverse('dashboard:members'))
        self.assertFalse(Business.objects.filter(id=new_biz.id).exists())

    def test_business_profile_editor(self):
        self.client.login(username='admin', password='adminpassword123')
        response = self.client.get(f"{reverse('dashboard:business_profile')}?biz={self.biz.id}")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Profil Usaha")
        self.assertContains(response, "Informasi Utama")
        self.assertContains(response, "Foto Produk")
        self.assertContains(response, "Kontak & Media Sosial")
        self.assertContains(response, "Username TikTok")
        self.assertContains(response, "/ 5 Foto")

    def _make_image_file(self, name='test.png', fmt='PNG'):
        buf = io.BytesIO()
        Image.new('RGB', (20, 20), color=(23, 72, 60)).save(buf, format=fmt)
        content_type = 'image/png' if fmt == 'PNG' else 'image/jpeg'
        return SimpleUploadedFile(name, buf.getvalue(), content_type=content_type)

    def test_tiktok_whatsapp_and_png_only_five_photos(self):
        temp_media = tempfile.mkdtemp()
        local_storages = {
            'default': {'BACKEND': 'django.core.files.storage.FileSystemStorage'},
            'staticfiles': {'BACKEND': 'django.contrib.staticfiles.storage.StaticFilesStorage'},
        }
        try:
            with override_settings(MEDIA_ROOT=temp_media, STORAGES=local_storages):
                self.client.login(username='admin', password='adminpassword123')

                # Save WhatsApp, Instagram, and TikTok
                res = self.client.post(f"{reverse('dashboard:business_profile')}?biz={self.biz.id}", {
                    'brand_name': self.biz.brand_name,
                    'category': self.cat_kuliner.id,
                    'description': self.biz.description,
                    'product_type': self.biz.product_type,
                    'phone_number': '081294587625',
                    'social_media': '@lanoix.patisserie',
                    'tiktok_username': '@lanoix.tiktok',
                    'business_address': self.biz.business_address,
                    'district': self.biz.district,
                    'active_tab': 'contact',
                })
                self.assertEqual(res.status_code, 302)
                self.biz.refresh_from_db()
                self.assertEqual(self.biz.tiktok_username, '@lanoix.tiktok')
                self.assertEqual(self.biz.phone_number, '081294587625')

                # Reject non-PNG file upload (JPEG)
                jpg_file = self._make_image_file('produk.jpg', fmt='JPEG')
                self.client.post(reverse('dashboard:business_image_upload', args=[self.biz.id]), {
                    'images': jpg_file,
                    'caption': 'Bukan PNG',
                    'image_type': 'product',
                })
                self.assertEqual(self.biz.images.count(), 0)

                # Reject non-PNG URL
                self.client.post(reverse('dashboard:business_image_upload', args=[self.biz.id]), {
                    'image_url': 'https://example.com/photo.jpg',
                    'caption': 'URL JPG',
                    'image_type': 'product',
                })
                self.assertEqual(self.biz.images.count(), 0)

                # Upload 5 valid PNG files (2 at once, then 3 one-by-one)
                self.client.post(reverse('dashboard:business_image_upload', args=[self.biz.id]), {
                    'images': [self._make_image_file('p1.png'), self._make_image_file('p2.png')],
                    'caption': 'Batch Awal',
                    'image_type': 'product',
                })
                self.assertEqual(self.biz.images.count(), 2)

                for i in range(3, 6):
                    self.client.post(reverse('dashboard:business_image_upload', args=[self.biz.id]), {
                        'images': self._make_image_file(f'p{i}.png'),
                        'caption': f'Produk Ke-{i}',
                        'image_type': 'product',
                    })
                self.assertEqual(self.biz.images.count(), 5)

                # Attempt 6th PNG upload -> remains 5
                self.client.post(reverse('dashboard:business_image_upload', args=[self.biz.id]), {
                    'images': self._make_image_file('p6.png'),
                    'caption': 'Produk Ke-6',
                    'image_type': 'product',
                })
                self.assertEqual(self.biz.images.count(), 5)

                # Verify public profile displays WhatsApp, Instagram, TikTok, and 5 product photos
                pub = self.client.get(reverse('businesses:detail', args=[self.biz.slug]))
                self.assertEqual(pub.status_code, 200)
                self.assertContains(pub, '081294587625')
                self.assertContains(pub, 'https://wa.me/6281294587625')
                self.assertContains(pub, '@lanoix.tiktok')
                self.assertContains(pub, '@lanoix.patisserie')
                self.assertContains(pub, '5 Foto Produk')
                self.assertContains(pub, 'Batch Awal')
                for i in range(3, 6):
                    self.assertContains(pub, f'Produk Ke-{i}')
        finally:
            shutil.rmtree(temp_media, ignore_errors=True)

    def test_member_list_separated_columns(self):
        self.client.login(username='admin', password='adminpassword123')
        res = self.client.get(reverse('dashboard:members'))
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, '<th>Anggota</th>')
        self.assertContains(res, '<th>Brand</th>')

    def test_legalitas_png_uploads(self):
        temp_media = tempfile.mkdtemp()
        local_storages = {
            'default': {'BACKEND': 'django.core.files.storage.FileSystemStorage'},
            'staticfiles': {'BACKEND': 'django.contrib.staticfiles.storage.StaticFilesStorage'},
        }
        try:
            with override_settings(MEDIA_ROOT=temp_media, STORAGES=local_storages):
                self.client.login(username='admin', password='adminpassword123')

                # Reject non-PNG for NIB
                bad_res = self.client.post(f"{reverse('dashboard:business_profile')}?biz={self.biz.id}", {
                    'brand_name': self.biz.brand_name,
                    'category': self.cat_kuliner.id,
                    'description': self.biz.description,
                    'product_type': self.biz.product_type,
                    'phone_number': self.biz.phone_number,
                    'business_address': self.biz.business_address,
                    'district': self.biz.district,
                    'nib_image': self._make_image_file('nib.jpg', fmt='JPEG'),
                    'active_tab': 'info',
                })
                self.assertEqual(bad_res.status_code, 200)
                self.assertContains(bad_res, 'File Surat NIB harus berformat PNG')
                self.biz.refresh_from_db()
                self.assertFalse(bool(self.biz.nib_image))

                # Upload all 4 PNG legalitas docs (NIB, Halal, PIRT, HAKI)
                good_res = self.client.post(f"{reverse('dashboard:business_profile')}?biz={self.biz.id}", {
                    'brand_name': self.biz.brand_name,
                    'category': self.cat_kuliner.id,
                    'description': self.biz.description,
                    'product_type': self.biz.product_type,
                    'phone_number': self.biz.phone_number,
                    'business_address': self.biz.business_address,
                    'district': self.biz.district,
                    'nib_image': self._make_image_file('nib.png'),
                    'halal_image': self._make_image_file('halal.png'),
                    'pirt_image': self._make_image_file('pirt.png'),
                    'haki_image': self._make_image_file('haki.png'),
                    'active_tab': 'info',
                })
                self.assertEqual(good_res.status_code, 302)
                self.biz.refresh_from_db()
                self.assertEqual(self.biz.legalitas_uploaded_count, 4)

                # Verify public profile displays all 4 legalitas
                pub = self.client.get(reverse('businesses:detail', args=[self.biz.slug]))
                self.assertEqual(pub.status_code, 200)
                self.assertContains(pub, '4 / 4 Terlampir')
                self.assertContains(pub, 'NIB')
                self.assertContains(pub, 'Surat Halal')
                self.assertContains(pub, 'PIRT')
                self.assertContains(pub, 'HAKI')
        finally:
            shutil.rmtree(temp_media, ignore_errors=True)

    def test_org_members_tab_and_edit_reflects_on_public_profile(self):
        self.client.login(username='admin', password='adminpassword123')

        # Dedicated sidebar tab page
        list_res = self.client.get(reverse('dashboard:org_members'))
        self.assertEqual(list_res.status_code, 200)
        self.assertContains(list_res, 'Pengurus PPKM')
        self.assertContains(list_res, 'Dewi Kaniawati, S.E.')

        # Edit existing pengurus info
        edit_url = reverse('dashboard:member_org_edit', args=[self.member.id])
        get_edit = self.client.get(edit_url)
        self.assertEqual(get_edit.status_code, 200)

        post_edit = self.client.post(edit_url, {
            'name': 'Dewi Kaniawati, S.E., M.M.',
            'position': 'Ketua Umum PPKM Kab. Bandung',
            'bio': 'Mengawal digitalisasi dan legalitas NIB, Halal, PIRT, dan HAKI untuk seluruh anggota PPKM.',
            'display_order': 1,
        })
        self.assertRedirects(post_edit, reverse('dashboard:org_members'))

        # Verify updated info appears on public Profil PPKM page
        pub_prof = self.client.get(reverse('organization:profile'))
        self.assertEqual(pub_prof.status_code, 200)
        self.assertContains(pub_prof, 'Dewi Kaniawati, S.E., M.M.')
        self.assertContains(pub_prof, 'Ketua Umum PPKM Kab. Bandung')
        self.assertContains(pub_prof, 'Mengawal digitalisasi dan legalitas NIB, Halal, PIRT, dan HAKI untuk seluruh anggota PPKM.')

    def test_updating_instagram_preserves_cloudinary_logo_url(self):
        cloudinary_url = 'https://res.cloudinary.com/demo/image/upload/v1/ppkm/business-logos/logo-1.jpg'
        self.biz.logo_url = cloudinary_url
        self.biz.save()
        self.assertTrue(self.biz.is_profile_complete)
        self.assertEqual(self.biz.get_image_url, cloudinary_url)

        self.client.login(username='admin', password='adminpassword123')
        res = self.client.post(f"{reverse('dashboard:business_profile')}?biz={self.biz.id}", {
            'brand_name': self.biz.brand_name,
            'category': self.cat_kuliner.id,
            'description': self.biz.description,
            'product_type': self.biz.product_type,
            'phone_number': self.biz.phone_number,
            'social_media': '@lanoix.baru',
            'tiktok_username': '@lanoix.tiktok',
            'business_address': self.biz.business_address,
            'district': self.biz.district,
            'active_tab': 'contact',
        })
        self.assertRedirects(res, f"{reverse('dashboard:business_profile')}?biz={self.biz.id}#tab-pane-contact")
        self.biz.refresh_from_db()
        self.assertEqual(self.biz.social_media, '@lanoix.baru')
        self.assertEqual(self.biz.logo_url, cloudinary_url)
        self.assertEqual(self.biz.get_image_url, cloudinary_url)
        self.assertTrue(self.biz.is_profile_complete)

    def test_editing_activity_and_org_member_preserves_external_urls_and_date_format(self):
        act_url = 'https://res.cloudinary.com/demo/image/upload/v1/ppkm/activities/act-1.jpg'
        self.activity.thumbnail_url = act_url
        self.activity.save()

        member_url = 'https://res.cloudinary.com/demo/image/upload/v1/ppkm/members/m-1.jpg'
        self.member.photograph_url = member_url
        self.member.save()

        self.client.login(username='admin', password='adminpassword123')

        # Activity edit GET must render ISO YYYY-MM-DD for <input type="date">
        act_edit_url = reverse('dashboard:activity_edit', args=[self.activity.id])
        get_act = self.client.get(act_edit_url)
        self.assertEqual(get_act.status_code, 200)
        self.assertContains(get_act, 'value="2024-10-14"')

        # Activity edit POST must preserve thumbnail_url
        post_act = self.client.post(act_edit_url, {
            'title': 'Pelatihan PPKM Updated',
            'date': '2024-10-15',
            'location': self.activity.location,
            'partner': self.activity.partner,
            'attendees_count': self.activity.attendees_count,
            'description': self.activity.description,
            'is_published': True,
        })
        self.assertRedirects(post_act, reverse('dashboard:activities'))
        self.activity.refresh_from_db()
        self.assertEqual(self.activity.thumbnail_url, act_url)
        self.assertEqual(self.activity.get_thumbnail_url, act_url)

        # Org member edit POST must preserve photograph_url
        post_mem = self.client.post(reverse('dashboard:member_org_edit', args=[self.member.id]), {
            'name': self.member.name,
            'position': 'Ketua Umum',
            'bio': 'Updated bio',
            'display_order': 1,
        })
        self.assertRedirects(post_mem, reverse('dashboard:org_members'))
        self.member.refresh_from_db()
        self.assertEqual(self.member.photograph_url, member_url)
        self.assertEqual(self.member.get_photograph_url, member_url)

    def test_social_handle_and_url_normalization(self):
        self.biz.social_media = 'https://www.instagram.com/lanoix.patisserie/?igsh=abc123'
        self.assertEqual(self.biz.instagram_handle, '@lanoix.patisserie')
        self.assertEqual(self.biz.instagram_url, 'https://www.instagram.com/lanoix.patisserie/?igsh=abc123')

        self.biz.social_media = 'instagram.com/lanoix.id/'
        self.assertEqual(self.biz.instagram_handle, '@lanoix.id')
        self.assertEqual(self.biz.instagram_url, 'https://instagram.com/lanoix.id')

        self.biz.social_media = 'https://instagram.com/'
        self.assertEqual(self.biz.instagram_handle, '')
        self.assertEqual(self.biz.instagram_url, '')

        self.biz.tiktok_username = 'tiktok.com/@lanoix.id/'
        self.assertEqual(self.biz.tiktok_handle, '@lanoix.id')
        self.assertEqual(self.biz.tiktok_url, 'https://www.tiktok.com/@lanoix.id')

    def test_invalid_query_params_handled_safely(self):
        self.client.login(username='admin', password='adminpassword123')
        res_biz = self.client.get(f"{reverse('dashboard:business_profile')}?biz=invalid")
        self.assertEqual(res_biz.status_code, 404)

        res_cat = self.client.get(f"{reverse('dashboard:members')}?kategori=invalid")
        self.assertEqual(res_cat.status_code, 200)
