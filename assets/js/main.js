/**
 * Les Caillasses - Gestion des interactions (menu mobile, clavier, etc.)
 */
document.addEventListener('DOMContentLoaded', () => {
  const navToggle = document.querySelector('.nav-toggle');
  const navMenu = document.querySelector('.nav-menu');

  const closeNav = () => {
    if (!navMenu || !navToggle) return;
    navMenu.classList.remove('open');
    navToggle.setAttribute('aria-expanded', 'false');
  };

  // Bascule du menu hamburger mobile
  if (navToggle && navMenu) {
    navToggle.addEventListener('click', () => {
      const isExpanded = navToggle.getAttribute('aria-expanded') === 'true';
      navToggle.setAttribute('aria-expanded', String(!isExpanded));
      navMenu.classList.toggle('open');
    });
  }

  // Fermeture du menu avec la touche Échap
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && navMenu && navMenu.classList.contains('open')) {
      const focusInsideNav = navMenu.contains(document.activeElement);
      closeNav();
      if (focusInsideNav && navToggle) {
        navToggle.focus();
      }
    }
  });

  // Fermeture du menu si on clique en dehors
  document.addEventListener('click', (e) => {
    if (navMenu && navToggle && !navMenu.contains(e.target) && !navToggle.contains(e.target)) {
      closeNav();
    }
  });

  // Bascule manuelle mode clair / sombre (suit le réglage système par défaut)
  const themeToggle = document.getElementById('theme-toggle');
  const systemDarkQuery = window.matchMedia ? window.matchMedia('(prefers-color-scheme: dark)') : null;

  const getEffectiveTheme = () => {
    const explicit = document.documentElement.getAttribute('data-theme');
    if (explicit === 'light' || explicit === 'dark') {
      return explicit;
    }
    return systemDarkQuery && systemDarkQuery.matches ? 'dark' : 'light';
  };

  const syncThemeButton = () => {
    if (!themeToggle) return;
    const isDark = getEffectiveTheme() === 'dark';
    const nextLabel = isDark ? 'Passer en mode clair' : 'Passer en mode sombre';
    themeToggle.setAttribute('aria-pressed', String(isDark));
    themeToggle.setAttribute('aria-label', nextLabel);
    themeToggle.setAttribute('title', nextLabel);
  };

  if (themeToggle) {
    syncThemeButton();
    themeToggle.addEventListener('click', () => {
      const next = getEffectiveTheme() === 'dark' ? 'light' : 'dark';
      document.documentElement.setAttribute('data-theme', next);
      try {
        localStorage.setItem('caillasses-theme', next);
      } catch (e) {}
      syncThemeButton();
    });

    if (systemDarkQuery && typeof systemDarkQuery.addEventListener === 'function') {
      systemDarkQuery.addEventListener('change', () => {
        if (!document.documentElement.getAttribute('data-theme')) {
          syncThemeButton();
        }
      });
    }
  }

  // Assemblage et ouverture de l'adresse de contact uniquement au clic (anti-spam)
  const decodePart = (b64) => atob(b64).split('').reverse().join('');
  document.querySelectorAll('.js-contact-email').forEach((link) => {
    link.addEventListener('click', (e) => {
      if (link.dataset.revealed === 'true') return;
      e.preventDefault();
      const u = link.dataset.u;
      const d = link.dataset.d;
      if (!u || !d) return;
      const email = `${decodePart(u)}@${decodePart(d)}`;
      link.href = `mailto:${email}`;
      link.textContent = email;
      link.dataset.revealed = 'true';
      window.location.href = `mailto:${email}`;
    });
  });
});
