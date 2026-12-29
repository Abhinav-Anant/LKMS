// Shows the school's notifications and an offline page. Nothing about the school or a child is cached.
const CACHE = "lkms-offline-v1";
const OFFLINE = "/offline.html";

self.addEventListener("install", (event) => {
  event.waitUntil(caches.open(CACHE).then((cache) => cache.add(OFFLINE)).then(() => self.skipWaiting()));
});

self.addEventListener("activate", (event) => event.waitUntil(self.clients.claim()));

self.addEventListener("fetch", (event) => {
  if (event.request.mode === "navigate") {
    event.respondWith(fetch(event.request).catch(() => caches.match(OFFLINE)));
  }
});

self.addEventListener("push", (event) => {
  const data = event.data ? event.data.json() : {};
  event.waitUntil(
    self.registration.showNotification(data.title || "School", {
      body: data.body || "",
      icon: "/api/v1/app/icon-192.png",
      data: { url: data.url || "/parent" },
    }),
  );
});

self.addEventListener("notificationclick", (event) => {
  event.notification.close();
  const url = new URL(event.notification.data.url, self.location.origin).href;
  event.waitUntil(
    self.clients.matchAll({ type: "window", includeUncontrolled: true }).then(async (windows) => {
      const open = windows.find((w) => new URL(w.url).pathname.startsWith("/parent"));
      if (!open) return self.clients.openWindow(url);
      await open.focus();
      // The page moves itself, which keeps the parent signed in (a reload might not).
      open.postMessage({ type: "open", url: event.notification.data.url });
    }),
  );
});
