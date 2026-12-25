// Offline-Betrieb der Handy-App (wird von baue_app.py erzeugt)
const CACHE = 'ecas-65f45d9c';
const DATEIEN = ['./', 'index.html', 'manifest.webmanifest', 'icon-192.png', 'icon-512.png'];
self.addEventListener('install', e => e.waitUntil(
  caches.open(CACHE).then(c => c.addAll(DATEIEN)).then(() => self.skipWaiting())));
self.addEventListener('activate', e => e.waitUntil(
  caches.keys().then(k => Promise.all(k.filter(n => n.startsWith('ecas-') && n !== CACHE).map(n => caches.delete(n))))
    .then(() => self.clients.claim())));
self.addEventListener('fetch', e => e.respondWith(
  fetch(e.request, {cache: 'no-cache'}).catch(() => caches.match(e.request, {ignoreSearch: true}))));
