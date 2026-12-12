const V = "porsuk-danis-acca38d0";
const DOSYALAR = ["./", "index.html", "manifest.webmanifest", "icon-192.png", "icon-512.png"];
self.addEventListener("install", e => e.waitUntil(caches.open(V).then(c => c.addAll(DOSYALAR)).then(() => self.skipWaiting())));
// Yalnızca bu uygulamanın eski kayıtları silinir; aynı adresteki oyunlara dokunulmaz
self.addEventListener("activate", e => e.waitUntil(caches.keys().then(k => Promise.all(k.filter(x => x.startsWith("porsuk-danis-") && x !== V).map(x => caches.delete(x)))).then(() => self.clients.claim())));
self.addEventListener("fetch", e => {
  if (e.request.method !== "GET" || !e.request.url.startsWith(self.registration.scope) || e.request.url.includes("yz.json")) return;
  e.respondWith(caches.open(V).then(c => c.match(e.request, { ignoreSearch: true }).then(r => r || fetch(e.request).then(y => { if (y.ok) c.put(e.request, y.clone()); return y; }))));
});
