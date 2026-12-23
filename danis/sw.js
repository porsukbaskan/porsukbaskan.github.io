const V = "porsuk-danis-9448c6e8";
const DOSYALAR = ["./", "index.html", "manifest.webmanifest", "icon-192.png", "icon-512.png"];
self.addEventListener("install", e => e.waitUntil(caches.open(V).then(c => c.addAll(DOSYALAR.map(d => new Request(d, { cache: "reload" })))).then(() => self.skipWaiting())));
// Yalnızca bu uygulamanın eski kayıtları silinir; aynı adresteki oyunlara dokunulmaz
self.addEventListener("activate", e => e.waitUntil(caches.keys().then(k => Promise.all(k.filter(x => x.startsWith("porsuk-danis-") && x !== V).map(x => caches.delete(x)))).then(() => self.clients.claim())));
self.addEventListener("fetch", e => {
  if (e.request.method !== "GET" || !e.request.url.startsWith(self.registration.scope) || e.request.url.includes("yz.json")) return;
  // Sayfanın kendisi: önce internetteki güncel hâli, 4 sn içinde gelmezse ya da internet yoksa kayıtlı olan
  if (e.request.mode === "navigate") return e.respondWith(caches.open(V).then(async c => {
    const kayit = await c.match("index.html"), ag = fetch(e.request.url, { cache: "no-cache" }).then(y => { if (y.ok && ["/danis/", "/danis/index.html"].includes(new URL(e.request.url).pathname)) c.put("index.html", y.clone()); return y; });
    if (!kayit) return ag;
    return Promise.race([ag.then(y => y.ok ? y : kayit), new Promise(t => setTimeout(() => t(kayit), 4000))]).catch(() => kayit);
  }));
  e.respondWith(caches.open(V).then(c => c.match(e.request, { ignoreSearch: true }).then(r => r || fetch(e.request).then(y => { if (y.ok) c.put(e.request, y.clone()); return y; }))));
});
