import json
from django.shortcuts import render, redirect, get_object_or_404
from django.http import Http404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Count, Q

from apps.businesses.models import Business, BusinessCategory, BusinessImage
from apps.activities.models import Activity
from apps.organization.models import CompanyProfile, OrganizationMember
from .forms import (
    MemberForm, BusinessProfileForm, BusinessImageUploadForm,
    ActivityForm, CompanyProfileForm, OrganizationMemberForm
)

@login_required
def dashboard_view(request):
    total_biz = Business.objects.count()
    kuliner_count = Business.objects.filter(category__name='Kuliner').count()
    craft_count = Business.objects.filter(category__name='Craft').count()
    fashion_count = Business.objects.filter(category__name='Fashion').count()

    # Top Districts Calculation
    district_data = Business.objects.values('district').annotate(total=Count('id')).order_by('-total')[:6]
    district_labels = [d['district'] for d in district_data]
    district_values = [d['total'] for d in district_data]

    # Profile Completion Metrics
    complete_count = Business.objects.filter(is_profile_complete=True).count()
    incomplete_count = max(0, total_biz - complete_count)
    complete_percentage = int((complete_count / total_biz * 100)) if total_biz > 0 else 0

    recent_businesses = Business.objects.select_related('category').order_by('-created_at')[:5]

    context = {
        'total_biz': total_biz,
        'kuliner_count': kuliner_count,
        'craft_count': craft_count,
        'fashion_count': fashion_count,
        'district_labels_json': json.dumps(district_labels),
        'district_values_json': json.dumps(district_values),
        'complete_count': complete_count,
        'incomplete_count': incomplete_count,
        'complete_percentage': complete_percentage,
        'recent_businesses': recent_businesses,
    }
    return render(request, 'admin/dashboard.html', context)


@login_required
def member_list_view(request):
    queryset = Business.objects.select_related('category').order_by('-created_at')

    # Search
    q = request.GET.get('q', '').strip()
    if q:
        queryset = queryset.filter(
            Q(brand_name__icontains=q) |
            Q(owner_name__icontains=q) |
            Q(district__icontains=q)
        )

    # Category Filter
    cat_id = request.GET.get('kategori', '').strip()
    if cat_id and cat_id.isdigit():
        queryset = queryset.filter(category_id=int(cat_id))
    else:
        cat_id = ''

    # District Filter
    dist = request.GET.get('kecamatan', '').strip()
    if dist:
        queryset = queryset.filter(district=dist)

    total_count = queryset.count()
    paginator = Paginator(queryset, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    categories = BusinessCategory.objects.all()
    districts = Business.objects.values_list('district', flat=True).distinct().order_by('district')

    context = {
        'page_obj': page_obj,
        'businesses': page_obj.object_list,
        'categories': categories,
        'districts': districts,
        'total_count': total_count,
        'search_q': q,
        'selected_cat': cat_id,
        'selected_dist': dist,
    }
    return render(request, 'admin/member_list.html', context)


@login_required
def member_create_view(request):
    if request.method == 'POST':
        form = MemberForm(request.POST, request.FILES)

        if form.is_valid():
            biz = form.save()
            messages.success(
                request,
                f"Anggota baru '{biz.brand_name}' ({biz.owner_name}) berhasil didaftarkan!"
            )
            return redirect('dashboard:members')
        else:
            messages.error(
                request,
                "Terdapat kesalahan pada formulir. Periksa kembali kolom yang ditandai."
            )
    else:
        form = MemberForm()

    return render(request, 'admin/member_form.html', {
        'form': form,
        'is_edit': False
    })

@login_required
def member_edit_view(request, pk):
    biz = get_object_or_404(Business, pk=pk)

    if request.method == 'POST':
        form = MemberForm(request.POST, request.FILES, instance=biz)

        if form.is_valid():
            biz = form.save()
            messages.success(
                request,
                f"Data anggota '{biz.brand_name}' berhasil diperbarui!"
            )
            return redirect('dashboard:members')
        else:
            messages.error(
                request,
                "Harap periksa kembali kolom yang ditandai."
            )
    else:
        form = MemberForm(instance=biz)

    return render(request, 'admin/member_form.html', {
        'form': form,
        'business': biz,
        'is_edit': True
    })

@login_required
def member_delete_view(request, pk):
    biz = get_object_or_404(Business, pk=pk)
    if request.method == 'POST':
        brand = biz.brand_name
        biz.delete()
        messages.success(request, f"Data usaha '{brand}' telah dihapus dari direktori.")
    return redirect('dashboard:members')


@login_required
def business_profile_editor_view(request):
    all_businesses = Business.objects.all().order_by('brand_name')

    selected_id = request.GET.get('biz')
    if selected_id:
        try:
            selected_biz = get_object_or_404(Business, pk=int(selected_id))
        except (ValueError, TypeError):
            raise Http404("Usaha tidak ditemukan.")
    else:
        selected_biz = all_businesses.first()

    if not selected_biz:
        messages.info(request, "Belum ada usaha terdaftar. Tambahkan usaha terlebih dahulu.")
        return redirect('dashboard:member_create')

    active_tab = 'info'
    if request.method == 'POST':
        form = BusinessProfileForm(request.POST, request.FILES, instance=selected_biz)
        requested_tab = request.POST.get('active_tab', 'info')
        tab_hash = f"#tab-pane-{requested_tab}" if requested_tab in ('info', 'photos', 'contact') else ""
        if form.is_valid():
            biz = form.save()
            messages.success(request, f"Showcase profil '{biz.brand_name}' berhasil disimpan!")
            return redirect(f"{request.path}?biz={biz.id}{tab_hash}")
        else:
            info_fields = {
                'brand_name', 'category', 'description', 'product_type', 'logo',
                'nib_image', 'halal_image', 'pirt_image', 'haki_image',
            }
            if requested_tab == 'contact' and not (info_fields & set(form.errors.keys())):
                active_tab = 'contact'
            messages.error(request, "Gagal menyimpan perubahan profil. Periksa formulir.")
    else:
        form = BusinessProfileForm(instance=selected_biz)

    upload_form = BusinessImageUploadForm()
    uploaded_images = list(selected_biz.images.all()[:5])
    max_photos = 5
    remaining_photo_slots = max(0, max_photos - len(uploaded_images))
    photo_slots = [uploaded_images[i] if i < len(uploaded_images) else None for i in range(max_photos)]

    context = {
        'all_businesses': all_businesses,
        'selected_biz': selected_biz,
        'form': form,
        'upload_form': upload_form,
        'uploaded_images': uploaded_images,
        'photo_slots': photo_slots,
        'max_photos': max_photos,
        'remaining_photo_slots': remaining_photo_slots,
        'active_tab': active_tab,
    }
    return render(request, 'admin/business_profile_editor.html', context)


@login_required
def business_image_upload_view(request, pk):
    biz = get_object_or_404(Business, pk=pk)
    max_photos = 5
    if request.method == 'POST':
        existing_count = biz.images.count()
        remaining = max_photos - existing_count
        if remaining <= 0:
            messages.error(request, "Maksimal 5 foto produk sudah tercapai. Hapus salah satu foto terlebih dahulu untuk mengunggah foto baru.")
            return redirect(f"/pengurus/profil-usaha/?biz={biz.id}#tab-pane-photos")

        files = request.FILES.getlist('images') or request.FILES.getlist('image')
        caption = request.POST.get('caption', '').strip()
        image_type = request.POST.get('image_type', 'product') or 'product'
        image_url = request.POST.get('image_url', '').strip()

        if files:
            saved_count = 0
            skipped_count = 0
            for f in files:
                if saved_count >= remaining:
                    skipped_count += 1
                    continue
                single_form = BusinessImageUploadForm(
                    data={'caption': caption, 'image_type': image_type},
                    files={'image': f}
                )
                if single_form.is_valid():
                    img = single_form.save(commit=False)
                    img.business = biz
                    img.save()
                    saved_count += 1
                else:
                    skipped_count += 1

            if saved_count > 0 and skipped_count == 0:
                messages.success(request, f"{saved_count} foto produk PNG berhasil ditambahkan ke profil {biz.brand_name}!")
            elif saved_count > 0 and skipped_count > 0:
                messages.success(request, f"{saved_count} foto produk PNG berhasil ditambahkan ({skipped_count} file dilewati karena bukan format PNG atau melebihi batas 5 foto).")
            else:
                messages.error(request, "Gagal mengunggah foto. Pastikan semua file berformat PNG (.png) yang valid.")
        elif image_url:
            form = BusinessImageUploadForm(request.POST, request.FILES)
            if form.is_valid():
                img = form.save(commit=False)
                img.business = biz
                img.save()
                messages.success(request, "Foto produk PNG berhasil ditambahkan!")
            else:
                messages.error(request, "Gagal mengunggah foto. Pastikan URL gambar mengarah ke file PNG (.png) yang valid.")
        else:
            messages.error(request, "Pilih minimal 1 berkas foto PNG (.png) atau masukkan URL gambar PNG terlebih dahulu.")
    return redirect(f"/pengurus/profil-usaha/?biz={biz.id}#tab-pane-photos")


@login_required
def business_image_delete_view(request, pk, image_id):
    biz = get_object_or_404(Business, pk=pk)
    image = get_object_or_404(BusinessImage, pk=image_id, business=biz)
    if request.method == 'POST':
        image.delete()
        messages.success(request, "Foto produk berhasil dihapus.")
    return redirect(f"/pengurus/profil-usaha/?biz={biz.id}#tab-pane-photos")


# Activity Management (Page 13)
@login_required
def activity_list_view(request):
    activities = Activity.objects.all().order_by('-date')
    return render(request, 'admin/activity_list.html', {'activities': activities})


@login_required
def activity_create_view(request):
    if request.method == 'POST':
        form = ActivityForm(request.POST, request.FILES)
        if form.is_valid():
            act = form.save()
            messages.success(request, f"Kegiatan '{act.title}' berhasil ditambahkan!")
            return redirect('dashboard:activities')
        else:
            messages.error(request, "Gagal menambahkan kegiatan. Periksa kembali isian formulir.")
    else:
        form = ActivityForm()
    return render(request, 'admin/activity_form.html', {'form': form, 'is_edit': False})


@login_required
def activity_edit_view(request, pk):
    act = get_object_or_404(Activity, pk=pk)
    if request.method == 'POST':
        form = ActivityForm(request.POST, request.FILES, instance=act)
        if form.is_valid():
            act = form.save()
            messages.success(request, f"Kegiatan '{act.title}' berhasil diperbarui!")
            return redirect('dashboard:activities')
        else:
            messages.error(request, "Gagal memperbarui kegiatan. Periksa kembali isian formulir.")
    else:
        form = ActivityForm(instance=act)
    return render(request, 'admin/activity_form.html', {'form': form, 'activity': act, 'is_edit': True})


@login_required
def activity_delete_view(request, pk):
    act = get_object_or_404(Activity, pk=pk)
    if request.method == 'POST':
        title = act.title
        act.delete()
        messages.success(request, f"Kegiatan '{title}' berhasil dihapus.")
    return redirect('dashboard:activities')


# Company Profile Management (Page 14)
@login_required
def company_profile_view(request):
    profile = CompanyProfile.objects.first()
    if not profile:
        profile = CompanyProfile.objects.create()

    if request.method == 'POST':
        form = CompanyProfileForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Data Company Profile & Visi Misi berhasil diperbarui!")
            return redirect('dashboard:company_profile')
    else:
        form = CompanyProfileForm(instance=profile)

    members = OrganizationMember.objects.all().order_by('display_order', 'id')
    member_form = OrganizationMemberForm()

    context = {
        'form': form,
        'profile': profile,
        'members': members,
        'member_form': member_form,
    }
    return render(request, 'admin/company_profile_editor.html', context)


@login_required
def org_members_list_view(request):
    members = OrganizationMember.objects.all().order_by('display_order', 'id')
    form = OrganizationMemberForm()
    return render(request, 'admin/org_members.html', {'members': members, 'form': form})


@login_required
def member_org_create_view(request):
    next_url = request.POST.get('next') or 'dashboard:org_members'
    if request.method == 'POST':
        form = OrganizationMemberForm(request.POST, request.FILES)
        if form.is_valid():
            m = form.save()
            messages.success(request, f"Pengurus '{m.name}' berhasil ditambahkan ke susunan organisasi!")
        else:
            messages.error(request, "Gagal menambahkan pengurus. Periksa isian form.")
    return redirect(next_url)


@login_required
def member_org_edit_view(request, pk):
    member = get_object_or_404(OrganizationMember, pk=pk)
    if request.method == 'POST':
        form = OrganizationMemberForm(request.POST, request.FILES, instance=member)
        if form.is_valid():
            m = form.save()
            messages.success(request, f"Data pengurus '{m.name}' berhasil diperbarui dan disinkronkan ke halaman Profil PPKM!")
            return redirect('dashboard:org_members')
        else:
            messages.error(request, "Gagal menyimpan perubahan. Periksa isian formulir.")
    else:
        form = OrganizationMemberForm(instance=member)

    return render(request, 'admin/org_member_form.html', {'form': form, 'member': member})


@login_required
def member_org_delete_view(request, pk):
    member = get_object_or_404(OrganizationMember, pk=pk)
    next_url = request.POST.get('next') or 'dashboard:org_members'
    if request.method == 'POST':
        name = member.name
        member.delete()
        messages.success(request, f"Pengurus '{name}' telah dihapus dari struktur organisasi.")
    return redirect(next_url)
