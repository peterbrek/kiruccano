// Internet mellett az oldal és a programlista mindig a hálózatról jön, így induláskor a legfrissebb fut.
// Internet nélkül a legutóbb letöltött példány indul.
const TAR = 'kiruccano-v1';
const ALAP = ['./', './programok.json', './manifest.webmanifest', './ikon-dombok-180.png'];
self.addEventListener('install', e => {
  e.waitUntil(caches.open(TAR).then(c => c.addAll(ALAP.map(f => new Request(f, { cache: 'reload' })))).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(k => Promise.all(k.filter(x => x !== TAR).map(x => caches.delete(x)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', e => {
  const req = e.request, url = new URL(req.url);
  if (req.method !== 'GET' || url.origin !== location.origin || url.pathname.endsWith('/version.json')) return;
  const oldal = req.mode === 'navigate' || url.pathname.endsWith('/') || url.pathname.endsWith('/index.html');
  const kulcs = oldal ? './' : req.url.split('?')[0];
  const tarolt = () => caches.match(kulcs);
  if (!oldal && !url.pathname.endsWith('/programok.json')) {
    e.respondWith(tarolt().then(r => r || fetch(req)));
    return;
  }
  const halo = fetch(req, { cache: 'no-cache' }).then(res => {
    if (res.ok) { const m = res.clone(); e.waitUntil(caches.open(TAR).then(c => c.put(kulcs, m))); }
    return res;
  });
  // Lassú hálózaton 5 másodperc után a tárolt példány indul, a friss közben eltárolódik.
  const ido = new Promise(ok => setTimeout(ok, 5000)).then(tarolt).then(r => r || halo);
  e.respondWith(Promise.race([halo.catch(() => tarolt().then(r => r || Response.error())), ido]));
});
