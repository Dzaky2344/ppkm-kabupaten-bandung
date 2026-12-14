
document.addEventListener("DOMContentLoaded", function () {
    const menuToggle = document.getElementById("mobileMenuToggle");
    const sidebar = document.getElementById("adminSidebar");
    const overlay = document.getElementById("adminSidebarOverlay");
    const closeButton = document.getElementById("sidebarCloseBtn");

    if (!menuToggle || !sidebar || !overlay) return;

    function openSidebar() {
        if (window.innerWidth > 768) return;

        document.body.classList.add("mobile-sidebar-open");
        menuToggle.setAttribute("aria-expanded", "true");
    }

    function closeSidebar() {
        document.body.classList.remove("mobile-sidebar-open");
        menuToggle.setAttribute("aria-expanded", "false");
    }

    menuToggle.addEventListener("click", function () {
        if (document.body.classList.contains("mobile-sidebar-open")) {
            closeSidebar();
        } else {
            openSidebar();
        }
    });

    closeButton?.addEventListener("click", closeSidebar);
    overlay.addEventListener("click", closeSidebar);

    sidebar.querySelectorAll("a").forEach(function (link) {
        link.addEventListener("click", closeSidebar);
    });

    document.addEventListener("keydown", function (event) {
        if (event.key === "Escape") closeSidebar();
    });

    window.addEventListener("resize", function () {
        if (window.innerWidth > 768) closeSidebar();
    });
});
