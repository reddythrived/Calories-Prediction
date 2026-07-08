document.addEventListener('DOMContentLoaded', () => {

    /* ─── Theme Switching ─────────────────────────────────── */
    const body        = document.body;
    const themeBtn    = document.getElementById('theme-toggle-btn');
    const themeBtnMob = document.getElementById('theme-toggle-btn-mobile');

    function applyTheme(isLight) {
        body.classList.toggle('light-theme', isLight);
        const icon = isLight ? 'fas fa-moon' : 'fas fa-sun';
        if (themeBtn)    themeBtn.querySelector('i').className = icon;
        if (themeBtnMob) themeBtnMob.querySelector('i').className = icon;
        localStorage.setItem('theme', isLight ? 'light' : 'dark');
    }

    // Restore saved theme
    const savedTheme = localStorage.getItem('theme');
    applyTheme(savedTheme === 'light');

    if (themeBtn) {
        themeBtn.addEventListener('click', () => {
            applyTheme(!body.classList.contains('light-theme'));
        });
    }
    if (themeBtnMob) {
        themeBtnMob.addEventListener('click', () => {
            applyTheme(!body.classList.contains('light-theme'));
        });
    }

    /* ─── Mobile Sidebar Drawer ───────────────────────────── */
    const sidebar        = document.getElementById('main-sidebar');
    const overlay        = document.getElementById('sidebar-overlay');
    const toggleBtn      = document.getElementById('sidebar-toggle-btn');

    function openSidebar() {
        if (!sidebar) return;
        sidebar.classList.add('mobile-open');
        overlay && overlay.classList.add('active');
        document.body.style.overflow = 'hidden'; // prevent background scroll
    }

    function closeSidebar() {
        if (!sidebar) return;
        sidebar.classList.remove('mobile-open');
        overlay && overlay.classList.remove('active');
        document.body.style.overflow = '';
    }

    if (toggleBtn) {
        toggleBtn.addEventListener('click', () => {
            sidebar && sidebar.classList.contains('mobile-open')
                ? closeSidebar()
                : openSidebar();
        });
    }

    // Close when overlay is tapped
    if (overlay) {
        overlay.addEventListener('click', closeSidebar);
    }

    // Close sidebar automatically when a nav link is clicked (mobile UX)
    if (sidebar) {
        sidebar.querySelectorAll('.nav-link-custom').forEach(link => {
            link.addEventListener('click', () => {
                if (window.innerWidth < 992) closeSidebar();
            });
        });
    }

    // Close sidebar on window resize to desktop size
    window.addEventListener('resize', () => {
        if (window.innerWidth >= 992) closeSidebar();
    });

    /* ─── Auto-dismiss Flash Alerts ──────────────────────── */
    document.querySelectorAll('.alert-dismissible').forEach(alert => {
        setTimeout(() => {
            const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
            if (bsAlert) bsAlert.close();
        }, 5000);
    });
});

