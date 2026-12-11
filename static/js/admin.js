// Admin Dashboard Interactive Scripts
document.addEventListener('DOMContentLoaded', () => {
  // Initialize Lucide Icons
  if (window.lucide) {
    window.lucide.createIcons();
  }

  // 1. Chart.js for Kecamatan Teratas
  const districtChartCanvas = document.getElementById('districtBarChart');
  if (districtChartCanvas && window.Chart) {
    try {
      const labels = JSON.parse(districtChartCanvas.dataset.labels || '[]');
      const values = JSON.parse(districtChartCanvas.dataset.values || '[]');

      new Chart(districtChartCanvas, {
        type: 'bar',
        data: {
          labels: labels,
          datasets: [{
            label: 'Jumlah Usaha',
            data: values,
            backgroundColor: '#17483C',
            hoverBackgroundColor: '#12382F',
            borderRadius: 6,
            barThickness: 20
          }]
        },
        options: {
          indexAxis: 'y',
          responsive: true,
          maintainAspectRatio: false,
          plugins: {
            legend: { display: false },
            tooltip: {
              backgroundColor: '#17483C',
              titleFont: { family: 'DM Sans', size: 12 },
              bodyFont: { family: 'DM Sans', size: 13 },
              padding: 10,
              cornerRadius: 6
            }
          },
          scales: {
            x: {
              beginAtZero: true,
              grid: { color: '#E5E8E3', drawBorder: false },
              ticks: { stepSize: 1, font: { family: 'DM Sans', size: 11 }, color: '#77817B' }
            },
            y: {
              grid: { display: false },
              ticks: { font: { family: 'DM Sans', size: 12, weight: '500' }, color: '#24342E' }
            }
          }
        }
      });
    } catch (e) {
      console.error('Error rendering district chart:', e);
    }
  }

  // 2. Profile Editor Tab Navigation (Page 11 & 12)
  const tabButtons = document.querySelectorAll('.editor-tab-btn');
  const tabPanes = document.querySelectorAll('.editor-tab-pane');
  const activeTabInput = document.getElementById('activeTabInput');

  function activateEditorTab(targetTab) {
    if (!targetTab) return;
    const exists = Array.from(tabPanes).some(p => p.id === `tab-pane-${targetTab}`);
    if (!exists) return;

    tabButtons.forEach(b => {
      b.classList.toggle('active', b.dataset.tab === targetTab);
    });
    tabPanes.forEach(pane => {
      pane.classList.toggle('active', pane.id === `tab-pane-${targetTab}`);
    });
    if (activeTabInput) {
      activeTabInput.value = targetTab;
    }
  }

  if (tabButtons.length > 0 && tabPanes.length > 0) {
    tabButtons.forEach(btn => {
      btn.addEventListener('click', () => {
        const targetTab = btn.dataset.tab;
        activateEditorTab(targetTab);
        if (history.replaceState) {
          history.replaceState(null, '', `${window.location.pathname}${window.location.search}#tab-pane-${targetTab}`);
        }
      });
    });

    if (window.location.hash && window.location.hash.startsWith('#tab-pane-')) {
      const hashTab = window.location.hash.replace('#tab-pane-', '');
      activateEditorTab(hashTab);
    }
  }

  // 3. Confirm Delete Handlers
  const deleteForms = document.querySelectorAll('.form-confirm-delete');
  deleteForms.forEach(form => {
    form.addEventListener('submit', (e) => {
      const itemTitle = form.dataset.itemTitle || 'item ini';
      if (!confirm(`Apakah Anda yakin ingin menghapus ${itemTitle}? Tindakan ini tidak dapat dibatalkan.`)) {
        e.preventDefault();
      }
    });
  });

  // 4. Auto dismiss alerts
  const alerts = document.querySelectorAll('.alert');
  alerts.forEach(alert => {
    setTimeout(() => {
      alert.style.transition = 'opacity 0.4s ease, transform 0.4s ease';
      alert.style.opacity = '0';
      alert.style.transform = 'translateY(-8px)';
      setTimeout(() => alert.remove(), 400);
    }, 4500);
  });
});
