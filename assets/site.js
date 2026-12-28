'use strict';

// Preserve old shared ?lang= URLs; current links use static language pages.
const legacyLanguage = new URLSearchParams(location.search).get('lang');
if (legacyLanguage === 'en' && document.documentElement.lang === 'pl') {
  const destination = document.getElementById('langBtn');
  if (destination) location.replace(destination.href + location.hash);
}

const downloads = [...document.querySelectorAll('.cv-download')];
for (const menu of downloads) {
  menu.addEventListener('toggle', () => {
    if (menu.open) downloads.forEach(other => { if (other !== menu) other.open = false; });
  });
}
document.addEventListener('click', event => {
  downloads.forEach(menu => { if (!menu.contains(event.target)) menu.open = false; });
});
document.addEventListener('keydown', event => {
  if (event.key !== 'Escape') return;
  for (const menu of downloads) {
    if (menu.open) {
      menu.open = false;
      menu.querySelector('summary').focus();
    }
  }
});

// Menu na wąskich ekranach: przeglądarka sama obsługuje otwieranie, Escape i kliknięcie obok.
const siteMenu = document.getElementById('menu');
if (siteMenu && 'popover' in HTMLElement.prototype) {
  const closeMenu = () => { if (siteMenu.matches(':popover-open')) siteMenu.hidePopover(); };
  siteMenu.addEventListener('click', event => { if (event.target.closest('a')) closeMenu(); });
  matchMedia('(min-width: 861px)').addEventListener('change', closeMenu);
}

const links = [...document.querySelectorAll('.console nav a[href^="#"]')];
const sections = links.map(link => document.getElementById(link.hash.slice(1))).filter(Boolean);
if (sections.length && 'IntersectionObserver' in window) {
  const visible = new Set();
  const observer = new IntersectionObserver(entries => {
    entries.forEach(entry => {
      if (entry.isIntersecting) visible.add(entry.target);
      else visible.delete(entry.target);
    });
    const active = sections.find(section => visible.has(section));
    for (const link of links) {
      if (active && link.hash === '#' + active.id) link.setAttribute('aria-current', 'location');
      else link.removeAttribute('aria-current');
    }
  }, {rootMargin: '-20% 0px -55% 0px'});
  sections.forEach(section => observer.observe(section));
}
