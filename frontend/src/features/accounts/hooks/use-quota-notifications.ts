import { useEffect, useState } from "react";
import { useTranslation } from "react-i18next";
import { toast } from "sonner";
import { z } from "zod";

import { del, get, put } from "@/lib/api-client";

const SUBSCRIPTION = "/api/quota-push/subscription";
const WORKER = "/quota-alerts.js";

function saveSubscription(subscription: PushSubscription) {
  return put(SUBSCRIPTION, z.void(), { body: subscription.toJSON() });
}

export function useQuotaNotifications() {
  const { t } = useTranslation();
  const [notify, setNotify] = useState(false);
  const [busy, setBusy] = useState(true);

  useEffect(() => {
    let mounted = true;
    async function restore() {
      try {
        if (!navigator.serviceWorker || window.Notification?.permission !== "granted") return;
        const registration = await navigator.serviceWorker.getRegistration("/");
        const existing = await registration?.pushManager?.getSubscription();
        if (existing && mounted) {
          await saveSubscription(existing);
          if (mounted) setNotify(true);
        }
      } catch {
        if (mounted) toast.error(t("accounts.page.pushFailed"));
      } finally {
        if (mounted) setBusy(false);
      }
    }
    void restore();
    return () => { mounted = false; };
  }, [t]);

  async function changeNotify(enabled: boolean) {
    if (busy) return;
    setBusy(true);
    try {
      if (!navigator.serviceWorker || !window.PushManager || !window.Notification) {
        toast.error(t("accounts.page.notificationUnavailable"));
        return;
      }
      if (enabled) {
        if (await Notification.requestPermission() !== "granted") {
          toast.error(t("accounts.page.notificationUnavailable"));
          return;
        }
        await navigator.serviceWorker.register(WORKER);
        const registration = await navigator.serviceWorker.ready;
        const key = await get("/api/quota-push/key", z.string());
        const subscription = await registration.pushManager.subscribe({ userVisibleOnly: true, applicationServerKey: key });
        try {
          await saveSubscription(subscription);
        } catch (error) {
          await subscription.unsubscribe();
          throw error;
        }
      } else {
        const registration = await navigator.serviceWorker.getRegistration("/");
        const subscription = await registration?.pushManager.getSubscription();
        if (subscription) {
          await del(SUBSCRIPTION, { body: { endpoint: subscription.endpoint } });
          await subscription.unsubscribe();
        }
      }
      setNotify(enabled);
    } catch {
      toast.error(t("accounts.page.pushFailed"));
    } finally {
      setBusy(false);
    }
  }

  return { notify, busy, changeNotify };
}
