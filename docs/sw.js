// Offline-Betrieb der Handy-App (wird von baue_app.py erzeugt)
const CACHE = 'ecas-21157495';
const DATEIEN = ['./', 'index.html', 'manifest.webmanifest', 'icon-192.png', 'icon-512.png'];
self.addEventListener('install', e => e.waitUntil(
  caches.open(CACHE).then(c => c.addAll(DATEIEN)).then(() => self.skipWaiting())));
self.addEventListener('activate', e => e.waitUntil(
  caches.keys().then(k => Promise.all(k.filter(n => n.startsWith('ecas-') && n !== CACHE).map(n => caches.delete(n))))
    .then(() => self.clients.claim())));
// Netz zuerst. Ohne Netz ODER bei einer Fehlerseite (z. B. 404, weil GitHub Pages aus ist)
// kommt die gespeicherte App.
self.addEventListener('fetch', e => e.respondWith((async () => {
  const gespeichert = () => caches.match(e.request, {ignoreSearch: true});
  try {
    const antwort = await fetch(e.request, {cache: 'no-cache'});
    return antwort.ok ? antwort : (await gespeichert()) || antwort;
  } catch (fehler) {
    return (await gespeichert()) || Response.error();
  }
})()));
