from django import forms
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import UploadedFile
from PIL import Image
from apps.businesses.models import Business, BusinessCategory, BusinessImage
from apps.activities.models import Activity
from apps.organization.models import CompanyProfile, OrganizationMember
import re


def validate_png_file(uploaded, field_label="gambar"):
    """Validate that a newly uploaded file is strictly a valid PNG (.png) image."""
    if not uploaded or not isinstance(uploaded, UploadedFile):
        return uploaded

    name_lower = (uploaded.name or '').lower()
    if not name_lower.endswith('.png'):
        raise ValidationError(f"File {field_label} harus berformat PNG (.png).")

    try:
        uploaded.seek(0)
        with Image.open(uploaded) as img:
            if img.format != 'PNG':
                raise ValidationError(f"File {field_label} harus benar-benar berformat PNG (.png).")
        uploaded.seek(0)
    except ValidationError:
        raise
    except Exception:
        raise ValidationError(f"File {field_label} PNG tidak valid atau rusak.")

    return uploaded


class MemberForm(forms.ModelForm):
    class Meta:
        model = Business
        fields = [
            'owner_name', 'phone_number', 'business_address',
            'brand_name', 'category', 'business_age', 'social_media', 'tiktok_username',
            'district', 'product_type', 'description', 'logo'
        ]
        widgets = {
            'owner_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nama lengkap pemilik usaha'}),
            'phone_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '081234567890'}),
            'business_address': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Alamat operasional atau workshop usaha'}),
            'brand_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nama brand / merek dagang'}),
            'category': forms.Select(attrs={'class': 'form-control'}),
            'business_age': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Contoh: 2 Tahun / 6 Bulan'}),
            'social_media': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '@namabrand / URL Instagram'}),
            'tiktok_username': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '@namabrand.tiktok'}),
            'district': forms.Select(attrs={'class': 'form-control'}),
            'product_type': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Contoh: Croissant, Sourdough, Cold Brew'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Deskripsi singkat profil bisnis...'}),
            'logo': forms.FileInput(attrs={'class': 'form-control'}),
        }
        
    def clean_business_age(self):
        value = (self.cleaned_data.get('business_age') or '').strip()

        pattern = r'^(?:\d+\s*tahun(?:\s+\d+\s*bulan)?|\d+\s*bulan)$'

        if not re.fullmatch(pattern, value, re.IGNORECASE):
            raise forms.ValidationError(
                'Format tidak valid. Contoh: 2 Tahun atau 6 Bulan.'
            )

        return value


class BusinessProfileForm(forms.ModelForm):
    class Meta:
        model = Business
        fields = [
            'brand_name', 'category', 'description', 'product_type', 'logo', 'logo_url',
            'nib_image', 'halal_image', 'pirt_image', 'haki_image',
            'phone_number', 'social_media', 'tiktok_username', 'business_address', 'district'
        ]
        widgets = {
            'brand_name': forms.TextInput(attrs={'class': 'form-control'}),
            'category': forms.Select(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'product_type': forms.TextInput(attrs={'class': 'form-control'}),
            'logo': forms.FileInput(attrs={'class': 'form-control'}),
            'logo_url': forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'https://...'}),
            'nib_image': forms.ClearableFileInput(attrs={'class': 'form-control', 'accept': '.png,image/png'}),
            'halal_image': forms.ClearableFileInput(attrs={'class': 'form-control', 'accept': '.png,image/png'}),
            'pirt_image': forms.ClearableFileInput(attrs={'class': 'form-control', 'accept': '.png,image/png'}),
            'haki_image': forms.ClearableFileInput(attrs={'class': 'form-control', 'accept': '.png,image/png'}),
            'phone_number': forms.TextInput(attrs={'class': 'form-control'}),
            'social_media': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '@username_instagram'}),
            'tiktok_username': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '@username_tiktok'}),
            'business_address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'district': forms.Select(attrs={'class': 'form-control'}),
        }

    def clean_nib_image(self):
        return validate_png_file(self.cleaned_data.get('nib_image'), "Surat NIB")

    def clean_halal_image(self):
        return validate_png_file(self.cleaned_data.get('halal_image'), "Surat Halal")

    def clean_pirt_image(self):
        return validate_png_file(self.cleaned_data.get('pirt_image'), "Surat PIRT")

    def clean_haki_image(self):
        return validate_png_file(self.cleaned_data.get('haki_image'), "Surat HAKI")


class BusinessImageUploadForm(forms.ModelForm):
    class Meta:
        model = BusinessImage
        fields = ['image', 'image_url', 'caption', 'image_type']
        widgets = {
            'image': forms.FileInput(attrs={'class': 'form-control', 'accept': '.png,image/png'}),
            'image_url': forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'https://.../foto.png'}),
            'caption': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Keterangan foto'}),
            'image_type': forms.Select(attrs={'class': 'form-control'}),
        }

    def clean_image(self):
        return validate_png_file(self.cleaned_data.get('image'), "foto produk")

    def clean_image_url(self):
        url = (self.cleaned_data.get('image_url') or '').strip()
        if not url:
            return url
        clean_path = url.split('?')[0].split('#')[0].lower()
        if not clean_path.endswith('.png'):
            raise ValidationError("URL foto produk harus mengarah ke file berformat PNG (.png).")
        return url


class ActivityForm(forms.ModelForm):
    class Meta:
        model = Activity
        fields = ['title', 'date', 'location', 'partner', 'attendees_count', 'thumbnail', 'thumbnail_url', 'description', 'is_published']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Judul kegiatan...'}),
            'date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'location': forms.TextInput(attrs={'class': 'form-control'}),
            'partner': forms.TextInput(attrs={'class': 'form-control'}),
            'attendees_count': forms.NumberInput(attrs={'class': 'form-control'}),
            'thumbnail': forms.FileInput(attrs={'class': 'form-control'}),
            'thumbnail_url': forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'https://...'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'is_published': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class CompanyProfileForm(forms.ModelForm):
    class Meta:
        model = CompanyProfile
        fields = ['title', 'tagline', 'hero_description', 'background', 'description', 'vision', 'mission', 'address', 'email', 'phone']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'tagline': forms.TextInput(attrs={'class': 'form-control'}),
            'hero_description': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'background': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'vision': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'mission': forms.Textarea(attrs={'class': 'form-control', 'rows': 5}),
            'address': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
        }


class OrganizationMemberForm(forms.ModelForm):
    class Meta:
        model = OrganizationMember
        fields = ['name', 'position', 'photograph', 'photograph_url', 'bio', 'display_order']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nama lengkap pengurus'}),
            'position': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Jabatan di PPKM'}),
            'photograph': forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'photograph_url': forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'https://...'}),
            'bio': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Tuliskan profil singkat atau informasi pengurus yang akan ditampilkan di halaman Profil PPKM publik...'}),
            'display_order': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
        }
