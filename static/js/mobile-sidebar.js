
document.addEventListener("DOMContentLoaded", function () {

    const menuToggle = document.getElementById("mobileMenuToggle");
    const sidebar = document.getElementById("adminSidebar");
    const overlay = document.getElementById("adminSidebarOverlay");
    const closeButton = document.getElementById("sidebarCloseBtn");

    if (!menuToggle || !sidebar || !overlay) {
        return;
    }

    // Open sidebar
    function openSidebar() {
        if (window.innerWidth > 768) return;

        document.body.classList.add("mobile-sidebar-open");

        menuToggle.setAttribute("aria-expanded", "true");
        menuToggle.setAttribute("aria-label", "Tutup menu navigasi");
    }

    // Close sidebar
    function closeSidebar() {
        document.body.classList.remove("mobile-sidebar-open");

        menuToggle.setAttribute("aria-expanded", "false");
        menuToggle.setAttribute("aria-label", "Buka menu navigasi");
    }

    // Hamburger button
    menuToggle.addEventListener("click", function () {

        const isOpen = document.body.classList.contains("mobile-sidebar-open");

        if (isOpen) {
            closeSidebar();
        } else {
            openSidebar();
        }

    });

    // Close button
    if (closeButton) {
        closeButton.addEventListener("click", closeSidebar);
    }

    // Close when clicking overlay
    overlay.addEventListener("click", closeSidebar);

    // Close when clicking navigation links
    sidebar.querySelectorAll("a").forEach(function (link) {

        link.addEventListener("click", function () {
            closeSidebar();
        });

    });

    // Close using Escape key
    document.addEventListener("keydown", function (event) {

        if (event.key === "Escape") {
            closeSidebar();
        }

    });

    // Close drawer when switching to desktop
    window.addEventListener("resize", function () {

        if (window.innerWidth > 768) {
            closeSidebar();
        }

    });

});
