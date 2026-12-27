// Lịch khám Tâm Anh: hỏi máy chủ bản mới trước. Mạng chậm quá 3 giây, máy chủ lỗi hoặc mất mạng thì mở bản đã lưu, bản mới vẫn tải ngầm.
const CACHE = 'ta-lich-v3', FONTS = 'ta-font-v1';
self.addEventListener('install', e => { self.skipWaiting(); e.waitUntil(caches.open(CACHE).then(c => c.addAll(['./', 'icon-192.png', 'manifest.webmanifest']).catch(() => {}))); });
self.addEventListener('activate', e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('ta-') && ![CACHE, FONTS].includes(k)).map(k => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener('fetch', e => {
  const r = e.request; if (r.method !== 'GET') return;
  const u = new URL(r.url);
  if (r.mode === 'navigate') {
    const net = fetch(u.origin + u.pathname, {cache: 'no-cache'}).then(async res => {
      if (!res.ok) throw new Error(res.status);
      const c = res.clone(); await caches.open(CACHE).then(x => x.put('./', c)).catch(() => {}); return res;
    });
    e.waitUntil(net.catch(() => {}));
    const slow = new Promise((_, no) => setTimeout(() => no(new Error('slow')), 3000));
    e.respondWith(Promise.race([net, slow]).catch(() => caches.match('./').then(m => m || net)));
    return;
  }
  if (/^fonts\.(googleapis|gstatic)\.com$/.test(u.hostname))
    e.respondWith(caches.open(FONTS).then(c => c.match(r).then(m => m || fetch(r).then(res => { if (res.ok || res.type === 'opaque') c.put(r, res.clone()); return res; }))));
});
