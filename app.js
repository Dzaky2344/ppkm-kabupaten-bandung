// Application State & Controller for PPKM Kabupaten Bandung Platform
let state = {
  businesses: [...initialBusinesses],
  team: [...teamMembers],
  activities: [...communityActivities],
  districts: [...districtStats],
  currentView: 'home', // 'home' | 'directory' | 'profile' | 'activities' | 'login' | 'admin-dashboard' | 'admin-members' | 'admin-showcase'
  isLoggedIn: false,
  currentUser: {
    name: "Dewi Kaniawati, S.E.",
    role: "Ketua Umum PPKM",
    email: "pengurus@ppkm-bandungkab.id"
  },
  filters: {
    category: 'Semua',
    district: 'Semua',
    search: ''
  },
  homePreviewCategory: 'Semua',
  selectedShowcaseBizId: 'biz-1',
  showcaseActiveTab: 'info', // 'info' | 'photos' | 'contact'
  selectedDetailBiz: null
};

// Helper: Calculate Category Counts
function getCategoryCounts() {
  const total = state.businesses.length;
  const kuliner = state.businesses.filter(b => b.category === 'Kuliner').length;
  const craft = state.businesses.filter(b => b.category === 'Craft').length;
  const fashion = state.businesses.filter(b => b.category === 'Fashion').length;
  return { total, kuliner, craft, fashion };
}

// Toast Notification System
function showToast(message, type = 'success') {
  const container = document.getElementById('toast-container');
  if (!container) return;

  const toastId = 'toast-' + Date.now();
  const iconName = type === 'success' ? 'check-circle' : (type === 'error' ? 'alert-triangle' : 'info');
  const bgClass = type === 'success' ? 'bg-[#133B2B] text-white border border-[#C2A25B]/40' : (type === 'error' ? 'bg-red-800 text-white' : 'bg-slate-800 text-white');

  const toastEl = document.createElement('div');
  toastEl.id = toastId;
  toastEl.className = `toast-animate flex items-center space-x-3 px-5 py-3.5 rounded-xl shadow-2xl ${bgClass} pointer-events-auto transition-all duration-300`;
  toastEl.innerHTML = `
    <i data-lucide="${iconName}" class="w-5 h-5 text-[#C2A25B] shrink-0"></i>
    <span class="text-sm font-medium tracking-wide">${message}</span>
    <button onclick="dismissToast('${toastId}')" class="ml-2 text-white/70 hover:text-white">
      <i data-lucide="x" class="w-4 h-4"></i>
    </button>
  `;

  container.appendChild(toastEl);
  lucide.createIcons();

  setTimeout(() => {
    dismissToast(toastId);
  }, 3800);
}

function dismissToast(toastId) {
  const el = document.getElementById(toastId);
  if (el) {
    el.style.opacity = '0';
    el.style.transform = 'translateY(-12px)';
    setTimeout(() => el.remove(), 300);
  }
}

// Router & View Switcher
function switchView(viewName) {
  // Guard admin views
  if (viewName.startsWith('admin-') && !state.isLoggedIn) {
    showToast('Silakan masuk terlebih dahulu sebagai pengurus.', 'error');
    switchView('login');
    return;
  }

  state.currentView = viewName;
  window.scrollTo({ top: 0, behavior: 'smooth' });

  const publicNavbar = document.getElementById('public-navbar');
  const adminLayout = document.getElementById('admin-layout');
  const publicViews = document.getElementById('public-views-container');
  const loginView = document.getElementById('login-view');

  // Toggle Visibility Sections
  if (viewName.startsWith('admin-')) {
    if (publicNavbar) publicNavbar.classList.add('hidden');
    if (publicViews) publicViews.classList.add('hidden');
    if (loginView) loginView.classList.add('hidden');
    if (adminLayout) adminLayout.classList.remove('hidden');

    renderAdminViews();
  } else if (viewName === 'login') {
    if (publicNavbar) publicNavbar.classList.remove('hidden');
    if (publicViews) publicViews.classList.add('hidden');
    if (adminLayout) adminLayout.classList.add('hidden');
    if (loginView) loginView.classList.remove('hidden');
  } else {
    // Public Views (home, directory, profile, activities)
    if (publicNavbar) publicNavbar.classList.remove('hidden');
    if (loginView) loginView.classList.add('hidden');
    if (adminLayout) adminLayout.classList.add('hidden');
    if (publicViews) publicViews.classList.remove('hidden');

    // Switch inner public subview
    document.querySelectorAll('.public-subview').forEach(el => el.classList.add('hidden'));
    const targetEl = document.getElementById(`view-${viewName}`);
    if (targetEl) targetEl.classList.remove('hidden');

    // Update active nav links
    document.querySelectorAll('.nav-link').forEach(link => {
      if (link.getAttribute('data-target') === viewName) {
        link.classList.add('active');
      } else {
        link.classList.remove('active');
      }
    });

    if (viewName === 'home') renderHome();
    if (viewName === 'directory') renderDirectory();
    if (viewName === 'profile') renderProfile();
    if (viewName === 'activities') renderActivities();
  }

  // Close mobile nav drawer if open
  closeMobileMenu();
  lucide.createIcons();
}

// Mobile Menu Handlers
function toggleMobileMenu() {
  const menu = document.getElementById('mobile-menu');
  if (menu) menu.classList.toggle('hidden');
}

function closeMobileMenu() {
  const menu = document.getElementById('mobile-menu');
  if (menu && !menu.classList.contains('hidden')) {
    menu.classList.add('hidden');
  }
}

// ----------------------------------------------------
// PUBLIC VIEW: HOME
// ----------------------------------------------------
function renderHome() {
  const counts = getCategoryCounts();

  // Update Hero Stats Pill & Section Counters
  const heroStatCount = document.getElementById('hero-biz-count');
  if (heroStatCount) heroStatCount.innerText = `${counts.total} Usaha Terdaftar`;

  const statTotal = document.getElementById('stat-total-biz');
  const statKuliner = document.getElementById('stat-kuliner-biz');
  const statCraft = document.getElementById('stat-craft-biz');
  const statFashion = document.getElementById('stat-fashion-biz');

  if (statTotal) statTotal.innerText = counts.total.toString().padStart(2, '0');
  if (statKuliner) statKuliner.innerText = counts.kuliner.toString().padStart(2, '0');
  if (statCraft) statCraft.innerText = counts.craft.toString().padStart(2, '0');
  if (statFashion) statFashion.innerText = counts.fashion.toString().padStart(2, '0');

  // Render Member Showcase Cards Grid on Home
  renderHomeMemberGrid();

  // Render Latest Activities Preview on Home
  renderHomeActivities();
}

function filterHomePreview(category) {
  state.homePreviewCategory = category;
  document.querySelectorAll('.home-tab-btn').forEach(btn => {
    if (btn.getAttribute('data-category') === category) {
      btn.className = "home-tab-btn px-5 py-2.5 rounded-full text-sm font-semibold transition-all bg-[#133B2B] text-[#FAF8F5] shadow-md";
    } else {
      btn.className = "home-tab-btn px-5 py-2.5 rounded-full text-sm font-semibold transition-all bg-white hover:bg-stone-100 text-stone-700 border border-stone-200";
    }
  });
  renderHomeMemberGrid();
  lucide.createIcons();
}

function renderHomeMemberGrid() {
  const gridContainer = document.getElementById('home-member-grid');
  if (!gridContainer) return;

  let filtered = state.businesses;
  if (state.homePreviewCategory !== 'Semua') {
    filtered = state.businesses.filter(b => b.category === state.homePreviewCategory);
  }

  // Take top 6 items for clean editorial display
  const itemsToShow = filtered.slice(0, 6);

  gridContainer.innerHTML = itemsToShow.map(biz => `
    <div class="card-editorial bg-white rounded-2xl overflow-hidden border border-stone-200/80 shadow-sm flex flex-col group cursor-pointer" onclick="openBusinessModal('${biz.id}')">
      <div class="relative h-56 overflow-hidden bg-stone-100">
        <img src="${biz.image}" alt="${biz.name}" class="w-full h-full object-cover group-hover:scale-105 transition-transform duration-500" loading="lazy" />
        <div class="absolute inset-0 bg-gradient-to-t from-black/60 via-transparent to-transparent"></div>
        <div class="absolute top-3 left-3 flex gap-2">
          <span class="px-3 py-1 rounded-full text-xs font-semibold tracking-wide uppercase shadow-sm ${getCategoryBadgeStyle(biz.category)}">
            ${biz.category}
          </span>
          <span class="px-2.5 py-1 rounded-full text-xs font-medium bg-black/50 text-white backdrop-blur-md">
            Kec. ${biz.district}
          </span>
        </div>
        <div class="absolute bottom-3 left-3 right-3 text-white">
          <p class="text-xs font-light text-stone-200">Owner: ${biz.owner}</p>
          <h4 class="font-serif-title text-xl font-bold tracking-tight text-white group-hover:text-[#E8D8A6] transition-colors">${biz.name}</h4>
        </div>
      </div>
      <div class="p-5 flex-1 flex flex-col justify-between">
        <p class="text-stone-600 text-sm line-clamp-2 leading-relaxed mb-4">
          ${biz.description}
        </p>
        <div class="pt-3 border-t border-stone-100 flex items-center justify-between text-xs font-medium text-stone-500">
          <span class="flex items-center text-[#133B2B]">
            <i data-lucide="package" class="w-3.5 h-3.5 mr-1 text-[#C2A25B]"></i>
            ${biz.products.length} Varian Produk
          </span>
          <span class="inline-flex items-center text-[#133B2B] font-semibold group-hover:translate-x-1 transition-transform">
            Detail Usaha <i data-lucide="arrow-right" class="w-3.5 h-3.5 ml-1"></i>
          </span>
        </div>
      </div>
    </div>
  `).join('');
}

function renderHomeActivities() {
  const container = document.getElementById('home-activities-container');
  if (!container) return;

  const latestActivities = state.activities.slice(0, 3);
  container.innerHTML = latestActivities.map(act => `
    <div class="card-editorial bg-[#FAF9F5] rounded-2xl border border-stone-200 overflow-hidden flex flex-col group">
      <div class="relative h-48 overflow-hidden bg-stone-200">
        <img src="${act.image}" alt="${act.title}" class="w-full h-full object-cover group-hover:scale-105 transition-transform duration-500" />
        <span class="absolute top-3 left-3 px-3 py-1 bg-[#133B2B]/90 backdrop-blur-md text-[#E8D8A6] text-xs font-semibold rounded-full">
          ${act.category}
        </span>
      </div>
      <div class="p-6 flex-1 flex flex-col justify-between">
        <div>
          <div class="flex items-center text-xs text-stone-500 space-x-3 mb-2.5">
            <span class="flex items-center"><i data-lucide="calendar" class="w-3.5 h-3.5 mr-1 text-[#C2A25B]"></i> ${act.date}</span>
            <span>•</span>
            <span class="flex items-center"><i data-lucide="users" class="w-3.5 h-3.5 mr-1 text-[#C2A25B]"></i> ${act.attendees} Peserta</span>
          </div>
          <h4 class="font-serif-title text-lg font-bold text-stone-900 group-hover:text-[#133B2B] transition-colors leading-snug mb-2">
            ${act.title}
          </h4>
          <p class="text-xs text-stone-600 line-clamp-2 leading-relaxed">
            ${act.summary}
          </p>
        </div>
        <div class="mt-4 pt-3 border-t border-stone-200/60 flex items-center justify-between text-xs">
          <span class="text-stone-500 truncate max-w-[200px]"><i data-lucide="map-pin" class="w-3 h-3 inline mr-1 text-stone-400"></i>${act.location}</span>
          <button onclick="switchView('activities')" class="text-[#133B2B] font-semibold hover:underline shrink-0">Lihat Dokumentasi</button>
        </div>
      </div>
    </div>
  `).join('');
}

// ----------------------------------------------------
// PUBLIC VIEW: DIRECTORY
// ----------------------------------------------------
function renderDirectory() {
  const container = document.getElementById('directory-grid');
  const countDisplay = document.getElementById('directory-count-display');
  if (!container) return;

  const searchQuery = state.filters.search.toLowerCase().trim();
  const selectedCat = state.filters.category;
  const selectedDist = state.filters.district;

  const filtered = state.businesses.filter(biz => {
    const matchesSearch = !searchQuery ||
      biz.name.toLowerCase().includes(searchQuery) ||
      biz.owner.toLowerCase().includes(searchQuery) ||
      biz.district.toLowerCase().includes(searchQuery) ||
      biz.products.some(p => p.toLowerCase().includes(searchQuery));

    const matchesCategory = selectedCat === 'Semua' || biz.category === selectedCat;
    const matchesDistrict = selectedDist === 'Semua' || biz.district === selectedDist;

    return matchesSearch && matchesCategory && matchesDistrict;
  });

  if (countDisplay) {
    countDisplay.innerText = `Menampilkan ${filtered.length} dari ${state.businesses.length} usaha lokal terdaftar`;
  }

  if (filtered.length === 0) {
    container.innerHTML = `
      <div class="col-span-full py-16 text-center bg-white rounded-3xl border border-dashed border-stone-300 p-8">
        <i data-lucide="search-x" class="w-12 h-12 text-stone-400 mx-auto mb-3"></i>
        <h4 class="font-serif-title text-xl font-bold text-stone-800">Tidak ada usaha yang sesuai kriteria</h4>
        <p class="text-sm text-stone-500 mt-1 max-w-md mx-auto">Coba gunakan kata kunci lain atau ubah filter kategori dan kecamatan di atas.</p>
        <button onclick="resetDirectoryFilters()" class="mt-4 px-5 py-2 bg-[#133B2B] text-white rounded-full text-xs font-semibold hover:bg-[#1D543F]">
          Reset Semua Filter
        </button>
      </div>
    `;
    lucide.createIcons();
    return;
  }

  container.innerHTML = filtered.map(biz => `
    <div class="card-editorial bg-white rounded-2xl overflow-hidden border border-stone-200/90 shadow-sm flex flex-col group">
      <div class="relative h-52 overflow-hidden bg-stone-100 cursor-pointer" onclick="openBusinessModal('${biz.id}')">
        <img src="${biz.image}" alt="${biz.name}" class="w-full h-full object-cover group-hover:scale-105 transition-transform duration-500" loading="lazy" />
        <div class="absolute inset-0 bg-gradient-to-t from-black/60 via-transparent to-transparent"></div>
        <div class="absolute top-3 left-3 flex gap-2">
          <span class="px-2.5 py-1 rounded-full text-xs font-semibold tracking-wide uppercase shadow-sm ${getCategoryBadgeStyle(biz.category)}">
            ${biz.category}
          </span>
          <span class="px-2 py-0.5 rounded-full text-xs font-medium bg-black/60 text-white backdrop-blur-sm">
            ${biz.district}
          </span>
        </div>
        ${biz.verified ? `
          <span class="absolute top-3 right-3 bg-emerald-600/90 text-white text-[11px] px-2.5 py-0.5 rounded-full font-medium flex items-center shadow-md">
            <i data-lucide="shield-check" class="w-3 h-3 mr-1"></i> Terverifikasi
          </span>
        ` : ''}
        <div class="absolute bottom-3 left-3 right-3 text-white">
          <p class="text-xs text-stone-300">Pemilik: <span class="text-white font-medium">${biz.owner}</span></p>
          <h3 class="font-serif-title text-xl font-bold text-white leading-tight group-hover:text-[#E8D8A6] transition-colors">${biz.name}</h3>
        </div>
      </div>

      <div class="p-5 flex-1 flex flex-col justify-between">
        <div>
          <p class="text-stone-600 text-xs line-clamp-2 leading-relaxed mb-3">
            ${biz.description}
          </p>
          
          <!-- Sample Product Tags -->
          <div class="flex flex-wrap gap-1.5 mb-4">
            ${biz.products.slice(0, 3).map(p => `
              <span class="bg-[#F4F4EE] text-stone-700 text-[11px] px-2 py-0.5 rounded-md border border-stone-200">
                ${p}
              </span>
            `).join('')}
            ${biz.products.length > 3 ? `<span class="text-[10px] text-stone-400 self-center">+${biz.products.length - 3} lagi</span>` : ''}
          </div>
        </div>

        <div class="pt-3 border-t border-stone-100 flex items-center justify-between gap-2">
          <button onclick="openBusinessModal('${biz.id}')" class="flex-1 py-2 px-3 text-xs font-semibold rounded-xl bg-stone-100 text-stone-700 hover:bg-[#133B2B] hover:text-white transition-colors text-center">
            Lihat Profil
          </button>
          <a href="https://wa.me/62${biz.phone.replace(/^0/, '')}?text=Halo%20${encodeURIComponent(biz.name)},%20saya%20tertarik%20dengan%20produk%20Anda%20dari%20Katalog%20PPKM%20Kabupaten%20Bandung." 
             target="_blank" rel="noopener noreferrer" 
             class="p-2 rounded-xl bg-emerald-50 text-emerald-700 hover:bg-emerald-600 hover:text-white transition-colors" title="Hubungi via WhatsApp">
            <i data-lucide="message-circle" class="w-4 h-4"></i>
          </a>
        </div>
      </div>
    </div>
  `).join('');

  lucide.createIcons();
}

function handleDirectoryCategoryChange(category) {
  state.filters.category = category;
  document.querySelectorAll('.dir-cat-filter').forEach(btn => {
    if (btn.getAttribute('data-category') === category) {
      btn.className = "dir-cat-filter px-4 py-2 rounded-full text-xs font-semibold transition-all bg-[#133B2B] text-[#FAF8F5] shadow-sm";
    } else {
      btn.className = "dir-cat-filter px-4 py-2 rounded-full text-xs font-semibold transition-all bg-white hover:bg-stone-100 text-stone-600 border border-stone-200";
    }
  });
  renderDirectory();
}

function handleDirectoryDistrictChange(event) {
  state.filters.district = event.target.value;
  renderDirectory();
}

function handleDirectorySearch(event) {
  state.filters.search = event.target.value;
  renderDirectory();
}

function resetDirectoryFilters() {
  state.filters.search = '';
  state.filters.category = 'Semua';
  state.filters.district = 'Semua';

  const searchInput = document.getElementById('dir-search-input');
  if (searchInput) searchInput.value = '';

  const distSelect = document.getElementById('dir-district-select');
  if (distSelect) distSelect.value = 'Semua';

  handleDirectoryCategoryChange('Semua');
}

// ----------------------------------------------------
// PUBLIC VIEW: PROFIL PPKM
// ----------------------------------------------------
function renderProfile() {
  const teamGrid = document.getElementById('team-grid');
  if (!teamGrid) return;

  teamGrid.innerHTML = state.team.map(member => `
    <div class="card-editorial bg-white rounded-3xl p-6 border border-stone-200/90 shadow-sm flex flex-col group">
      <div class="relative mb-5 overflow-hidden rounded-2xl aspect-square bg-stone-100">
        <img src="${member.avatar}" alt="${member.fullName}" class="w-full h-full object-cover object-top group-hover:scale-105 transition-transform duration-500" />
        <div class="absolute inset-0 bg-gradient-to-t from-black/50 via-transparent to-transparent"></div>
        <span class="absolute bottom-3 left-3 bg-[#133B2B]/90 backdrop-blur-md text-[#E8D8A6] text-xs font-semibold px-3 py-1 rounded-full">
          Masa Bakti ${member.period}
        </span>
      </div>
      <div class="flex-1 flex flex-col">
        <span class="text-xs font-bold text-[#133B2B] uppercase tracking-wider mb-1">${member.role}</span>
        <h4 class="font-serif-title text-xl font-bold text-stone-900 group-hover:text-[#133B2B] transition-colors mb-2">${member.fullName}</h4>
        <p class="text-xs text-stone-600 leading-relaxed flex-1 mb-4">
          ${member.bio}
        </p>
        <div class="pt-4 border-t border-stone-100 flex items-center justify-between text-xs text-stone-500">
          <a href="mailto:${member.email}" class="flex items-center hover:text-[#133B2B] transition-colors">
            <i data-lucide="mail" class="w-3.5 h-3.5 mr-1 text-[#C2A25B]"></i> Email
          </a>
          <a href="tel:${member.phone}" class="flex items-center hover:text-[#133B2B] transition-colors">
            <i data-lucide="phone" class="w-3.5 h-3.5 mr-1 text-[#C2A25B]"></i> Kontak
          </a>
        </div>
      </div>
    </div>
  `).join('');

  lucide.createIcons();
}

// ----------------------------------------------------
// PUBLIC VIEW: KEGIATAN
// ----------------------------------------------------
function renderActivities() {
  const container = document.getElementById('activities-timeline');
  if (!container) return;

  container.innerHTML = state.activities.map((act, idx) => `
    <div class="relative pl-8 md:pl-10 pb-12 border-l-2 border-[#133B2B]/20 last:border-l-transparent last:pb-0 group">
      <!-- Timeline Node Marker -->
      <div class="absolute -left-[9px] top-0 w-4 h-4 rounded-full bg-[#133B2B] border-4 border-[#FAF8F5] shadow-md group-hover:scale-125 transition-transform"></div>

      <div class="card-editorial bg-white rounded-3xl p-6 md:p-8 border border-stone-200/90 shadow-sm grid grid-cols-1 md:grid-cols-12 gap-6 items-center">
        <div class="md:col-span-5 rounded-2xl overflow-hidden aspect-[4/3] bg-stone-100">
          <img src="${act.image}" alt="${act.title}" class="w-full h-full object-cover group-hover:scale-105 transition-transform duration-500" />
        </div>
        <div class="md:col-span-7 flex flex-col justify-between">
          <div>
            <div class="flex flex-wrap items-center gap-2 mb-3">
              <span class="px-3 py-1 rounded-full text-xs font-semibold bg-[#133B2B] text-[#E8D8A6]">
                ${act.category}
              </span>
              <span class="px-2.5 py-0.5 rounded-full text-xs font-medium ${act.status === 'Selesai' ? 'bg-emerald-100 text-emerald-800' : 'bg-amber-100 text-amber-800'}">
                ${act.status}
              </span>
              <span class="text-xs text-stone-500 flex items-center ml-auto">
                <i data-lucide="calendar" class="w-3.5 h-3.5 mr-1 text-[#C2A25B]"></i> ${act.date}
              </span>
            </div>

            <h3 class="font-serif-title text-xl md:text-2xl font-bold text-stone-900 mb-3 leading-snug group-hover:text-[#133B2B] transition-colors">
              ${act.title}
            </h3>

            <p class="text-stone-600 text-sm leading-relaxed mb-4">
              ${act.summary}
            </p>

            <div class="grid grid-cols-1 sm:grid-cols-2 gap-2 text-xs text-stone-600 mb-5 bg-[#FAF9F5] p-3.5 rounded-xl border border-stone-200">
              <div class="flex items-center">
                <i data-lucide="clock" class="w-3.5 h-3.5 mr-2 text-[#C2A25B] shrink-0"></i>
                <span>${act.time}</span>
              </div>
              <div class="flex items-center">
                <i data-lucide="users" class="w-3.5 h-3.5 mr-2 text-[#C2A25B] shrink-0"></i>
                <span>${act.attendees} Peserta UMKM</span>
              </div>
              <div class="flex items-center sm:col-span-2">
                <i data-lucide="map-pin" class="w-3.5 h-3.5 mr-2 text-[#C2A25B] shrink-0"></i>
                <span class="truncate">${act.location}</span>
              </div>
              <div class="flex items-center sm:col-span-2">
                <i data-lucide="award" class="w-3.5 h-3.5 mr-2 text-[#C2A25B] shrink-0"></i>
                <span class="truncate">Kolaborasi: ${act.partner}</span>
              </div>
            </div>
          </div>

          <div class="flex items-center justify-between pt-2">
            <span class="text-xs text-stone-400">Dokumentasi Arsip PPKM Kab. Bandung</span>
            <button onclick="showToast('Foto dokumentasi lengkap resolusi tinggi dapat diakses melalui sekretariat.', 'info')" class="text-xs font-semibold text-[#133B2B] hover:text-[#C2A25B] flex items-center">
              Galeri Lengkap <i data-lucide="external-link" class="w-3.5 h-3.5 ml-1"></i>
            </button>
          </div>
        </div>
      </div>
    </div>
  `).join('');

  lucide.createIcons();
}

// ----------------------------------------------------
// DETAIL MODAL LOGIC
// ----------------------------------------------------
function openBusinessModal(bizId) {
  const biz = state.businesses.find(b => b.id === bizId);
  if (!biz) return;

  state.selectedDetailBiz = biz;
  const modal = document.getElementById('biz-detail-modal');
  const content = document.getElementById('biz-detail-modal-content');
  if (!modal || !content) return;

  content.innerHTML = `
    <div class="relative bg-white rounded-3xl overflow-hidden shadow-2xl max-w-2xl w-full mx-4 border border-stone-200 max-h-[90vh] flex flex-col">
      <!-- Modal Header Image -->
      <div class="relative h-64 shrink-0 bg-stone-900">
        <img src="${biz.image}" alt="${biz.name}" class="w-full h-full object-cover opacity-90" />
        <div class="absolute inset-0 bg-gradient-to-t from-black/80 via-black/30 to-transparent"></div>
        <button onclick="closeBusinessModal()" class="absolute top-4 right-4 w-9 h-9 rounded-full bg-black/50 text-white hover:bg-black/80 flex items-center justify-center transition-colors backdrop-blur-md">
          <i data-lucide="x" class="w-5 h-5"></i>
        </button>

        <div class="absolute top-4 left-4 flex gap-2">
          <span class="px-3 py-1 rounded-full text-xs font-semibold tracking-wide uppercase shadow-sm ${getCategoryBadgeStyle(biz.category)}">
            ${biz.category}
          </span>
          <span class="px-3 py-1 rounded-full text-xs font-medium bg-black/60 text-white backdrop-blur-sm">
            Kec. ${biz.district}
          </span>
        </div>

        <div class="absolute bottom-4 left-6 right-6 text-white">
          <h2 class="font-serif-title text-2xl md:text-3xl font-bold text-white mb-1">${biz.name}</h2>
          <p class="text-xs md:text-sm text-stone-200 flex items-center">
            <i data-lucide="user-check" class="w-4 h-4 mr-1.5 text-[#C2A25B]"></i> Pemilik Usaha: <strong class="ml-1 text-white">${biz.owner}</strong>
          </p>
        </div>
      </div>

      <!-- Modal Body -->
      <div class="p-6 md:p-8 overflow-y-auto space-y-6">
        <div>
          <h4 class="text-xs font-bold uppercase tracking-wider text-stone-400 mb-2">Tentang Usaha & Brand</h4>
          <p class="text-stone-700 text-sm leading-relaxed">${biz.description}</p>
        </div>

        <div>
          <h4 class="text-xs font-bold uppercase tracking-wider text-stone-400 mb-2.5">Produk Unggulan</h4>
          <div class="flex flex-wrap gap-2">
            ${biz.products.map(p => `
              <span class="px-3 py-1.5 bg-[#FAF9F5] text-stone-800 rounded-xl text-xs font-medium border border-stone-200 flex items-center">
                <i data-lucide="check" class="w-3.5 h-3.5 mr-1.5 text-emerald-600"></i> ${p}
              </span>
            `).join('')}
          </div>
        </div>

        <div class="grid grid-cols-1 md:grid-cols-2 gap-4 bg-[#F4F4EE] p-4 rounded-2xl border border-stone-200 text-xs text-stone-700">
          <div>
            <span class="font-semibold block text-stone-900 mb-1 flex items-center">
              <i data-lucide="map-pin" class="w-3.5 h-3.5 mr-1 text-[#133B2B]"></i> Alamat Operasional:
            </span>
            <p>${biz.address}</p>
          </div>
          <div>
            <span class="font-semibold block text-stone-900 mb-1 flex items-center">
              <i data-lucide="calendar" class="w-3.5 h-3.5 mr-1 text-[#133B2B]"></i> Terdaftar di PPKM:
            </span>
            <p>${biz.joinedDate || 'Januari 2024'}</p>
          </div>
        </div>

        <!-- Kelengkapan Profil -->
        <div>
          <div class="flex justify-between items-center text-xs mb-1.5">
            <span class="font-semibold text-stone-700">Status Kelengkapan Profil Usaha</span>
            <span class="font-bold text-[#133B2B]">${biz.completeProfile || 90}%</span>
          </div>
          <div class="w-full h-2 bg-stone-200 rounded-full overflow-hidden">
            <div class="h-full bg-emerald-600 rounded-full" style="width: ${biz.completeProfile || 90}%"></div>
          </div>
        </div>
      </div>

      <!-- Modal Footer Action -->
      <div class="p-6 bg-stone-50 border-t border-stone-200 flex flex-wrap items-center justify-between gap-3">
        <div class="text-xs text-stone-500">
          Instagram: <a href="https://instagram.com" target="_blank" class="font-semibold text-[#133B2B] hover:underline">${biz.instagram}</a>
        </div>
        <div class="flex items-center space-x-3">
          <button onclick="closeBusinessModal()" class="px-5 py-2.5 rounded-xl text-xs font-semibold text-stone-600 hover:bg-stone-200 transition-colors">
            Tutup
          </button>
          <a href="https://wa.me/62${biz.phone.replace(/^0/, '')}?text=Halo%20${encodeURIComponent(biz.name)},%20saya%20ingin%20memesan%20atau%20bertanya%20seputar%20produk%20Anda." 
             target="_blank" rel="noopener noreferrer" 
             class="px-5 py-2.5 rounded-xl text-xs font-semibold bg-emerald-700 hover:bg-emerald-800 text-white flex items-center shadow-md transition-colors">
            <i data-lucide="message-circle" class="w-4 h-4 mr-2"></i> Hubungi Pemilik Usaha
          </a>
        </div>
      </div>
    </div>
  `;

  modal.classList.remove('hidden');
  lucide.createIcons();
}

function closeBusinessModal() {
  const modal = document.getElementById('biz-detail-modal');
  if (modal) modal.classList.add('hidden');
}

// ----------------------------------------------------
// AUTH & LOGIN LOGIC
// ----------------------------------------------------
function handleLoginSubmit(event) {
  event.preventDefault();
  const emailInput = document.getElementById('login-email').value;
  const passwordInput = document.getElementById('login-password').value;

  if (!emailInput) {
    showToast('Mohon masukkan email pengurus.', 'error');
    return;
  }

  // Simulated authentication success
  state.isLoggedIn = true;
  state.currentUser.email = emailInput;

  showToast('Berhasil masuk! Selamat datang di Portal Pengurus PPKM.', 'success');
  switchView('admin-dashboard');
}

function quickFillLogin() {
  document.getElementById('login-email').value = 'pengurus@ppkm-bandungkab.id';
  document.getElementById('login-password').value = 'ppkmbandung2024';
  showToast('Kredensial pengurus terisi otomatis. Klik Masuk!', 'info');
}

function handleLogout() {
  state.isLoggedIn = false;
  showToast('Anda telah keluar dari Portal Pengurus.', 'info');
  switchView('home');
}

// ----------------------------------------------------
// ADMIN DASHBOARD & MANAGEMENT
// ----------------------------------------------------
function renderAdminViews() {
  const adminViewName = state.currentView;

  // Toggle admin subviews
  document.querySelectorAll('.admin-subview').forEach(v => v.classList.add('hidden'));
  const targetSubView = document.getElementById(`view-${adminViewName}`);
  if (targetSubView) targetSubView.classList.remove('hidden');

  // Update admin sidebar links
  document.querySelectorAll('.admin-nav-item').forEach(item => {
    if (item.getAttribute('data-target') === adminViewName) {
      item.className = "admin-nav-item flex items-center px-4 py-3 text-sm font-semibold rounded-xl bg-[#FAF8F5]/10 text-[#C2A25B] border-l-4 border-[#C2A25B] transition-colors";
    } else {
      item.className = "admin-nav-item flex items-center px-4 py-3 text-sm font-medium text-stone-300 hover:bg-white/5 hover:text-white rounded-xl transition-colors";
    }
  });

  if (adminViewName === 'admin-dashboard') renderAdminDashboard();
  if (adminViewName === 'admin-members') renderAdminMembersTable();
  if (adminViewName === 'admin-showcase') renderAdminShowcaseEditor();
}

function renderAdminDashboard() {
  const counts = getCategoryCounts();

  const elTotal = document.getElementById('admin-stat-total');
  const elKuliner = document.getElementById('admin-stat-kuliner');
  const elCraft = document.getElementById('admin-stat-craft');
  const elFashion = document.getElementById('admin-stat-fashion');

  if (elTotal) elTotal.innerText = counts.total;
  if (elKuliner) elKuliner.innerText = counts.kuliner;
  if (elCraft) elCraft.innerText = counts.craft;
  if (elFashion) elFashion.innerText = counts.fashion;

  // Render District Stats Bar
  const districtList = document.getElementById('admin-district-stats');
  if (districtList) {
    districtList.innerHTML = state.districts.map(d => `
      <div class="space-y-1.5">
        <div class="flex justify-between text-xs font-semibold text-stone-700">
          <span>Kecamatan ${d.name}</span>
          <span class="text-[#133B2B]">${d.count} Usaha (${d.percentage}%)</span>
        </div>
        <div class="w-full h-2.5 bg-stone-100 rounded-full overflow-hidden border border-stone-200">
          <div class="h-full bg-[#133B2B] rounded-full transition-all duration-700" style="width: ${d.percentage}%"></div>
        </div>
      </div>
    `).join('');
  }

  // Render Recent Added Members in Dashboard
  const recentTable = document.getElementById('admin-recent-members');
  if (recentTable) {
    const recents = state.businesses.slice(-5).reverse();
    recentTable.innerHTML = recents.map(biz => `
      <tr class="border-b border-stone-100 hover:bg-stone-50/70 transition-colors">
        <td class="py-3 px-4">
          <div class="flex items-center space-x-3">
            <img src="${biz.image}" class="w-9 h-9 rounded-lg object-cover" />
            <div>
              <p class="font-bold text-stone-900 text-xs">${biz.name}</p>
              <p class="text-[11px] text-stone-500">${biz.owner}</p>
            </div>
          </div>
        </td>
        <td class="py-3 px-4 text-xs font-semibold text-stone-700">${biz.category}</td>
        <td class="py-3 px-4 text-xs text-stone-600">${biz.district}</td>
        <td class="py-3 px-4">
          <span class="px-2 py-0.5 rounded-full text-[11px] font-medium bg-emerald-100 text-emerald-800">
            Terverifikasi
          </span>
        </td>
      </tr>
    `).join('');
  }
}

// ----------------------------------------------------
// ADMIN: MEMBER DATA MANAGEMENT
// ----------------------------------------------------
let memberTableFilter = { category: 'Semua', search: '' };

function renderAdminMembersTable() {
  const tbody = document.getElementById('admin-members-tbody');
  const countBadge = document.getElementById('admin-members-count-badge');
  if (!tbody) return;

  const filtered = state.businesses.filter(biz => {
    const matchesSearch = !memberTableFilter.search ||
      biz.name.toLowerCase().includes(memberTableFilter.search.toLowerCase()) ||
      biz.owner.toLowerCase().includes(memberTableFilter.search.toLowerCase()) ||
      biz.district.toLowerCase().includes(memberTableFilter.search.toLowerCase());

    const matchesCat = memberTableFilter.category === 'Semua' || biz.category === memberTableFilter.category;
    return matchesSearch && matchesCat;
  });

  if (countBadge) countBadge.innerText = `${filtered.length} Anggota`;

  if (filtered.length === 0) {
    tbody.innerHTML = `
      <tr>
        <td colspan="6" class="text-center py-10 text-stone-400 text-sm">
          Tidak ada data anggota ditemukan.
        </td>
      </tr>
    `;
    return;
  }

  tbody.innerHTML = filtered.map(biz => `
    <tr class="border-b border-stone-100 hover:bg-stone-50/80 transition-colors">
      <td class="py-3.5 px-4">
        <div class="flex items-center space-x-3">
          <img src="${biz.image}" class="w-10 h-10 rounded-xl object-cover border border-stone-200 shrink-0" />
          <div>
            <h5 class="font-bold text-xs text-stone-900">${biz.name}</h5>
            <p class="text-[11px] text-stone-500">${biz.owner}</p>
          </div>
        </div>
      </td>
      <td class="py-3.5 px-4">
        <span class="px-2.5 py-0.5 rounded-full text-[11px] font-semibold ${getCategoryBadgeStyle(biz.category)}">
          ${biz.category}
        </span>
      </td>
      <td class="py-3.5 px-4 text-xs text-stone-700">Kec. ${biz.district}</td>
      <td class="py-3.5 px-4 text-xs font-mono text-stone-600">${biz.phone}</td>
      <td class="py-3.5 px-4">
        <div class="flex items-center space-x-2">
          <div class="w-16 h-2 bg-stone-200 rounded-full overflow-hidden">
            <div class="h-full bg-emerald-600 rounded-full" style="width: ${biz.completeProfile || 85}%"></div>
          </div>
          <span class="text-[10px] font-bold text-stone-600">${biz.completeProfile || 85}%</span>
        </div>
      </td>
      <td class="py-3.5 px-4 text-right">
        <div class="flex items-center justify-end space-x-1.5">
          <button onclick="openBusinessModal('${biz.id}')" class="p-1.5 rounded-lg text-stone-500 hover:text-stone-900 hover:bg-stone-200" title="Pratinjau Publik">
            <i data-lucide="eye" class="w-4 h-4"></i>
          </button>
          <button onclick="selectBusinessForShowcase('${biz.id}'); switchView('admin-showcase');" class="p-1.5 rounded-lg text-emerald-700 hover:bg-emerald-100" title="Edit Showcase Profil">
            <i data-lucide="edit-3" class="w-4 h-4"></i>
          </button>
          <button onclick="handleDeleteMember('${biz.id}')" class="p-1.5 rounded-lg text-red-600 hover:bg-red-100" title="Hapus Data">
            <i data-lucide="trash-2" class="w-4 h-4"></i>
          </button>
        </div>
      </td>
    </tr>
  `).join('');

  lucide.createIcons();
}

function handleMemberSearch(event) {
  memberTableFilter.search = event.target.value;
  renderAdminMembersTable();
}

function handleMemberCategoryFilter(category) {
  memberTableFilter.category = category;
  renderAdminMembersTable();
}

// Add New Member Modal Form
function openAddMemberModal() {
  const modal = document.getElementById('add-member-modal');
  if (modal) modal.classList.remove('hidden');
}

function closeAddMemberModal() {
  const modal = document.getElementById('add-member-modal');
  if (modal) modal.classList.add('hidden');
}

function handleAddMemberSubmit(event) {
  event.preventDefault();

  const brandName = document.getElementById('new-brand-name').value.trim();
  const ownerName = document.getElementById('new-owner-name').value.trim();
  const category = document.getElementById('new-category').value;
  const district = document.getElementById('new-district').value.trim();
  const address = document.getElementById('new-address').value.trim();
  const phone = document.getElementById('new-phone').value.trim();
  const instagram = document.getElementById('new-instagram').value.trim() || '@ppkm_member';
  const productsRaw = document.getElementById('new-products').value.trim();
  const description = document.getElementById('new-description').value.trim();
  let image = document.getElementById('new-image').value.trim();

  if (!brandName || !ownerName || !phone) {
    showToast('Harap lengkapi nama brand, pemilik, dan nomor telepon.', 'error');
    return;
  }

  if (!image) {
    // Provide nice thematic fallback
    if (category === 'Kuliner') image = 'https://images.unsplash.com/photo-1555396273-367ea4eb4db5?auto=format&fit=crop&w=800&q=80';
    else if (category === 'Fashion') image = 'https://images.unsplash.com/photo-1489987707025-afc232f7ea0f?auto=format&fit=crop&w=800&q=80';
    else image = 'https://images.unsplash.com/photo-1513519245088-0e12902e5a38?auto=format&fit=crop&w=800&q=80';
  }

  const products = productsRaw ? productsRaw.split(',').map(s => s.trim()) : ['Produk Khas Kab. Bandung'];

  const newBiz = {
    id: 'biz-' + (state.businesses.length + 1) + '-' + Date.now().toString().slice(-4),
    name: brandName,
    owner: ownerName,
    category: category,
    district: district || 'Soreang',
    address: address || 'Kabupaten Bandung',
    phone: phone,
    instagram: instagram.startsWith('@') ? instagram : '@' + instagram,
    description: description || 'Usaha lokal anggota aktif PPKM Kabupaten Bandung.',
    products: products,
    image: image,
    verified: true,
    completeProfile: 90,
    joinedDate: 'Hari Ini'
  };

  // Add to state
  state.businesses.unshift(newBiz);

  // Reset form
  document.getElementById('add-member-form').reset();
  closeAddMemberModal();

  showToast(`Usaha "${brandName}" berhasil didaftarkan!`, 'success');

  // Re-render
  renderAdminMembersTable();
  renderAdminDashboard();
}

function handleDeleteMember(bizId) {
  const biz = state.businesses.find(b => b.id === bizId);
  if (!biz) return;

  if (confirm(`Apakah Anda yakin ingin menghapus "${biz.name}" dari direktori PPKM?`)) {
    state.businesses = state.businesses.filter(b => b.id !== bizId);
    showToast(`"${biz.name}" berhasil dihapus.`, 'info');
    renderAdminMembersTable();
    renderAdminDashboard();
  }
}

// ----------------------------------------------------
// ADMIN: SHOWCASE / CONTENT MANAGEMENT
// ----------------------------------------------------
function renderAdminShowcaseEditor() {
  const select = document.getElementById('showcase-biz-select');
  if (!select) return;

  // Populate Select Options
  select.innerHTML = state.businesses.map(b => `
    <option value="${b.id}" ${b.id === state.selectedShowcaseBizId ? 'selected' : ''}>
      ${b.name} (${b.owner}) - ${b.category}
    </option>
  `).join('');

  loadSelectedBizToShowcaseForm();
}

function selectBusinessForShowcase(bizId) {
  state.selectedShowcaseBizId = bizId;
  const select = document.getElementById('showcase-biz-select');
  if (select) select.value = bizId;
  loadSelectedBizToShowcaseForm();
}

function loadSelectedBizToShowcaseForm() {
  const biz = state.businesses.find(b => b.id === state.selectedShowcaseBizId);
  if (!biz) return;

  // Form Fields
  const nameInput = document.getElementById('edit-biz-name');
  const ownerInput = document.getElementById('edit-biz-owner');
  const catInput = document.getElementById('edit-biz-category');
  const descInput = document.getElementById('edit-biz-desc');
  const prodInput = document.getElementById('edit-biz-products');
  const imgInput = document.getElementById('edit-biz-image');
  const phoneInput = document.getElementById('edit-biz-phone');
  const igInput = document.getElementById('edit-biz-ig');
  const addressInput = document.getElementById('edit-biz-address');

  if (nameInput) nameInput.value = biz.name;
  if (ownerInput) ownerInput.value = biz.owner;
  if (catInput) catInput.value = biz.category;
  if (descInput) descInput.value = biz.description;
  if (prodInput) prodInput.value = biz.products.join(', ');
  if (imgInput) imgInput.value = biz.image;
  if (phoneInput) phoneInput.value = biz.phone;
  if (igInput) igInput.value = biz.instagram;
  if (addressInput) addressInput.value = biz.address;

  // Update Live Preview Card
  renderShowcaseLivePreview(biz);
}

function renderShowcaseLivePreview(biz) {
  const preview = document.getElementById('showcase-live-preview');
  if (!preview) return;

  preview.innerHTML = `
    <div class="card-editorial bg-white rounded-2xl overflow-hidden border border-stone-200 shadow-md">
      <div class="relative h-44 overflow-hidden bg-stone-100">
        <img src="${biz.image}" alt="${biz.name}" class="w-full h-full object-cover" />
        <span class="absolute top-3 left-3 px-2.5 py-0.5 rounded-full text-xs font-semibold ${getCategoryBadgeStyle(biz.category)}">
          ${biz.category}
        </span>
        <span class="absolute top-3 right-3 px-2.5 py-0.5 rounded-full text-xs font-medium bg-black/60 text-white backdrop-blur-sm">
          Kec. ${biz.district}
        </span>
      </div>
      <div class="p-5">
        <h4 class="font-serif-title text-lg font-bold text-stone-900">${biz.name}</h4>
        <p class="text-xs text-[#133B2B] font-medium mb-2">Pemilik: ${biz.owner}</p>
        <p class="text-xs text-stone-600 line-clamp-2 leading-relaxed mb-3">${biz.description}</p>
        <div class="pt-3 border-t border-stone-100 flex items-center justify-between text-xs text-stone-500">
          <span><i data-lucide="phone" class="w-3.5 h-3.5 inline mr-1 text-[#C2A25B]"></i>${biz.phone}</span>
          <span class="text-emerald-700 font-semibold">${biz.instagram}</span>
        </div>
      </div>
    </div>
  `;

  lucide.createIcons();
}

function switchShowcaseTab(tabKey) {
  state.showcaseActiveTab = tabKey;
  document.querySelectorAll('.showcase-tab-btn').forEach(btn => {
    if (btn.getAttribute('data-tab') === tabKey) {
      btn.className = "showcase-tab-btn pb-3 text-sm font-bold border-b-2 border-[#133B2B] text-[#133B2B] transition-colors";
    } else {
      btn.className = "showcase-tab-btn pb-3 text-sm font-medium border-b-2 border-transparent text-stone-500 hover:text-stone-800 transition-colors";
    }
  });

  document.querySelectorAll('.showcase-tab-content').forEach(c => c.classList.add('hidden'));
  const targetContent = document.getElementById(`showcase-tab-${tabKey}`);
  if (targetContent) targetContent.classList.remove('hidden');
}

function handleSaveShowcase(event) {
  event.preventDefault();

  const bizIndex = state.businesses.findIndex(b => b.id === state.selectedShowcaseBizId);
  if (bizIndex === -1) return;

  const name = document.getElementById('edit-biz-name').value.trim();
  const owner = document.getElementById('edit-biz-owner').value.trim();
  const category = document.getElementById('edit-biz-category').value;
  const desc = document.getElementById('edit-biz-desc').value.trim();
  const prodRaw = document.getElementById('edit-biz-products').value.trim();
  const image = document.getElementById('edit-biz-image').value.trim();
  const phone = document.getElementById('edit-biz-phone').value.trim();
  const instagram = document.getElementById('edit-biz-ig').value.trim();
  const address = document.getElementById('edit-biz-address').value.trim();

  state.businesses[bizIndex] = {
    ...state.businesses[bizIndex],
    name,
    owner,
    category,
    description: desc,
    products: prodRaw.split(',').map(s => s.trim()),
    image,
    phone,
    instagram,
    address
  };

  showToast(`Profil usaha "${name}" berhasil diperbarui!`, 'success');
  loadSelectedBizToShowcaseForm();
}

// ----------------------------------------------------
// UI UTILITIES & INITIALIZATION
// ----------------------------------------------------
function getCategoryBadgeStyle(cat) {
  switch (cat) {
    case 'Kuliner':
      return 'bg-amber-100 text-amber-900 border border-amber-300';
    case 'Craft':
      return 'bg-emerald-100 text-emerald-900 border border-emerald-300';
    case 'Fashion':
      return 'bg-rose-100 text-rose-900 border border-rose-300';
    default:
      return 'bg-stone-100 text-stone-800 border border-stone-200';
  }
}

// Window load init
document.addEventListener('DOMContentLoaded', () => {
  // Populate District dropdown in Directory filter
  const distSelect = document.getElementById('dir-district-select');
  if (distSelect) {
    const uniqueDistricts = Array.from(new Set(state.businesses.map(b => b.district))).sort();
    uniqueDistricts.forEach(d => {
      const opt = document.createElement('option');
      opt.value = d;
      opt.innerText = `Kecamatan ${d}`;
      distSelect.appendChild(opt);
    });
  }

  // Initial View
  switchView('home');
});
