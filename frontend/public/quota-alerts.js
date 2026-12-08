// This worker only handles quota notifications. The dashboard owns navigation and caching.
self.addEventListener("push", (event) => {
  const changes = event.data.json();
  const percent = new Intl.NumberFormat(self.navigator.language, { maximumFractionDigits: 1, style: "percent" });
  const body = Object.entries(changes).map(([window, [before, after]]) => {
    const current = after == null ? "—" : percent.format(after / 100);
    const changed = before != null && after != null && before !== after;
    return `${window}   ${changed ? percent.format(before / 100) + " → " : ""}${current}`;
  }).join("\n");
  event.waitUntil(self.registration.showNotification("Codex LB · Quota", { body, tag: "quota-milestones" }));
});

self.addEventListener("notificationclick", (event) => {
  event.notification.close();
  event.waitUntil(self.clients.openWindow("/accounts"));
});

self.addEventListener("pushsubscriptionchange", (event) => {
  event.waitUntil((async () => {
    // Revocation can also fire this event. Only sync a browser-issued replacement.
    if (!event.newSubscription) return;
    const path = "/api/quota-push/subscription";
    const headers = { "Content-Type": "application/json" };
    const saved = await fetch(path, {
      method: "PUT", headers, body: JSON.stringify(event.newSubscription.toJSON()),
    });
    if (saved.ok && event.oldSubscription && event.oldSubscription.endpoint !== event.newSubscription.endpoint) {
      await fetch(path, { method: "DELETE", headers, body: JSON.stringify({ endpoint: event.oldSubscription.endpoint }) });
    }
  })());
});
