/** App notifications for parents on this device. */

import { api } from "./api";

const PATH = "/parent/push/";

export const pushSupported = () => "serviceWorker" in navigator && "PushManager" in window && "Notification" in window;

async function current() {
  const registration = await navigator.serviceWorker.getRegistration();
  return registration?.pushManager.getSubscription() ?? null;
}

function keyBytes(key: string) {
  const text = atob(key.replace(/-/g, "+").replace(/_/g, "/"));
  return Uint8Array.from(text, (c) => c.charCodeAt(0));
}

function sameKey(subscription: PushSubscription, key: Uint8Array) {
  const used = subscription.options.applicationServerKey;
  return !!used && new Uint8Array(used).join() === key.join();
}

async function subscribe() {
  const { public_key } = await api.get<{ public_key: string }>(PATH);
  const key = keyBytes(public_key);
  const registration = await navigator.serviceWorker.ready;
  let subscription = await registration.pushManager.getSubscription();
  // The server's key changed: the old subscription no longer works.
  if (subscription && !sameKey(subscription, key)) {
    await subscription.unsubscribe();
    subscription = null;
  }
  subscription ??= await registration.pushManager.subscribe({ userVisibleOnly: true, applicationServerKey: key });
  await api.post(PATH, subscription.toJSON());
}

export async function enablePush() {
  if ((await Notification.requestPermission()) !== "granted") {
    throw new Error("Notifications are blocked. Allow them for this site in your browser's settings, then try again.");
  }
  await subscribe();
}

export async function disablePush() {
  if (!pushSupported()) return;
  const subscription = await current();
  if (!subscription) return;
  await subscription.unsubscribe();
  await api.delete(PATH, { endpoint: subscription.endpoint });
}

/** Are notifications on here? If so, make sure the server still knows this device. */
export async function syncPush() {
  if (!pushSupported() || Notification.permission !== "granted" || !(await current())) return false;
  await subscribe();
  return true;
}
