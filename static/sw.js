const CACHE = "monitor-palawija-v6";
const SHELL = [
  "/static/index.html", "/static/manifest.json", "/static/icon.svg", "/static/logo.svg",
  "/static/icon-192.png", "/static/icon-512.png", "/static/icon-maskable-512.png"
];

self.addEventListener("install", e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(SHELL)).then(() => self.skipWaiting()));
});

self.addEventListener("activate", e => {
  e.waitUntil(
    caches.keys()
      .then(keys => Promise.all(keys.filter(k => k !== CACHE).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", e => {
  const url = new URL(e.request.url);
  if (e.request.method !== "GET" || url.origin !== self.location.origin || url.pathname.startsWith("/api/")) return;
  e.respondWith(
    fetch(e.request)
      .then(res => {
        const copy = res.clone();
        caches.open(CACHE).then(c => c.put(e.request, copy));
        return res;
      })
      .catch(() => caches.match(e.request))
  );
});

// Notifikasi pengingat dari server
self.addEventListener("push", e => {
  let data = { title: "Monitor Palawija", body: "Ada kegiatan kebun.", url: "/" };
  try { data = { ...data, ...e.data.json() }; } catch (err) { /* pakai teks bawaan */ }
  e.waitUntil(self.registration.showNotification(data.title, {
    body: data.body,
    icon: "/static/icon-192.png",
    badge: "/static/icon-192.png",
    tag: "palawija-jadwal",
    data: { url: data.url || "/" }
  }));
});

self.addEventListener("notificationclick", e => {
  e.notification.close();
  const url = (e.notification.data && e.notification.data.url) || "/";
  e.waitUntil(
    self.clients.matchAll({ type: "window", includeUncontrolled: true }).then(list => {
      for (const c of list) { if ("focus" in c) return c.focus(); }
      return self.clients.openWindow(url);
    })
  );
});
