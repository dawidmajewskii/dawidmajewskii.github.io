'use strict';

const video = document.querySelector('.hud video');
const button = document.getElementById('soundBtn');
if (video && button) {
  const english = document.documentElement.lang === 'en';
  const syncSound = () => {
    const audible = !video.muted && video.volume > 0;
    button.classList.toggle('is-on', audible);
    button.setAttribute('aria-pressed', String(audible));
    const label = english
      ? (audible ? 'Mute sound' : 'Enable sound')
      : (audible ? 'Wyłącz dźwięk' : 'Włącz dźwięk');
    button.title = label;
    button.setAttribute('aria-label', label);
  };
  video.addEventListener('volumechange', syncSound);
  button.addEventListener('click', async () => {
    const enable = video.muted || video.volume === 0;
    video.muted = !enable;
    if (enable && video.volume === 0) video.volume = 1;
    syncSound();
    if (enable && video.paused) {
      try { await video.play(); }
      catch { /* Native controls remain available when playback is declined. */ }
    }
  });
  syncSound();
}
