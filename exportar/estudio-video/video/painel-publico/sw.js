// Service worker do painel: só mostra os avisos (push) e abre o painel ao tocar.
self.addEventListener("push", (e) => {
  let d = {};
  try { d = e.data.json(); } catch { d = { title: "Estúdio de Vídeo", body: e.data ? e.data.text() : "" }; }
  e.waitUntil(self.registration.showNotification(d.title || "Estúdio de Vídeo", { body: d.body || "", tag: d.tag, icon: "icone-192.png", badge: "icone-192.png", data: { url: d.url || "/" } }));
});
self.addEventListener("notificationclick", (e) => {
  e.notification.close();
  const url = (e.notification.data && e.notification.data.url) || "/";
  e.waitUntil(clients.matchAll({ type: "window", includeUncontrolled: true }).then((ws) => {
    for (const w of ws) if (w.url.startsWith(self.location.origin)) return w.focus();
    return clients.openWindow(url);
  }));
});
