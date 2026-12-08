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
});
