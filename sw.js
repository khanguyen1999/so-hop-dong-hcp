// Sổ hợp đồng HCP — mở được khi mất mạng.
// Trang app: lấy bản mới từ mạng trước, mất mạng mới dùng bản đã lưu. Thư viện / font có số phiên bản trong link: lưu lại dùng lâu dài.
// Không đụng tới Supabase (dữ liệu, đăng nhập luôn đi thẳng mạng).
const CACHE = 'hcp-shell-2026.12.27.3', LIBS = 'hcp-libs-v1';
self.addEventListener('install', e => { self.skipWaiting(); e.waitUntil(caches.open(CACHE).then(c => c.addAll(['./', 'index.html', 'icon.svg', 'manifest.webmanifest']).catch(() => {}))); });
self.addEventListener('activate', e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => ![CACHE, LIBS].includes(k)).map(k => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener('fetch', e => {
  const r = e.request; if (r.method !== 'GET') return;
  const u = new URL(r.url);
  if (/supabase\.(co|in)$/.test(u.hostname)) return;
  if (u.origin === location.origin) {
    if (u.pathname.endsWith('ver.json')) return;
    e.respondWith(fetch(r).then(res => { if (res.ok && (r.mode === 'navigate' || /\.(html|svg|png|webmanifest|ttf|woff2)$/.test(u.pathname) || u.pathname.endsWith('/'))) { const c = res.clone(); caches.open(CACHE).then(x => x.put(r.mode === 'navigate' ? 'index.html' : r, c)); } return res; })
      .catch(() => caches.match(r.mode === 'navigate' ? 'index.html' : r, {ignoreSearch:true}).then(m => m || caches.match('index.html'))));
    return;
  }
  if (/^(cdn\.jsdelivr\.net|fonts\.googleapis\.com|fonts\.gstatic\.com|cdnjs\.cloudflare\.com|unpkg\.com)$/.test(u.hostname)) {
    e.respondWith(caches.open(LIBS).then(c => c.match(r).then(m => m || fetch(r).then(res => { if (res.ok || res.type === 'opaque') c.put(r, res.clone()); return res; }))));
  }
});
