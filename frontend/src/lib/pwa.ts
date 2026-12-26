/** Installing LKMS as an app on a phone or computer. */

export interface InstallPrompt extends Event {
  prompt: () => Promise<void>;
}

let installPrompt: InstallPrompt | null = null;
const listeners = new Set<() => void>();

export const getInstallPrompt = () => installPrompt;

export function onInstallPrompt(listener: () => void) {
  listeners.add(listener);
  return () => void listeners.delete(listener);
}

function setPrompt(prompt: InstallPrompt | null) {
  installPrompt = prompt;
  listeners.forEach((l) => l());
}

/** Opened from the home screen icon rather than in a browser tab. */
export const isStandalone = () =>
  window.matchMedia("(display-mode: standalone)").matches || (navigator as { standalone?: boolean }).standalone === true;

export const isIos = () =>
  /iphone|ipad|ipod/i.test(navigator.userAgent) || (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1);

export function setUpApp() {
  // The browser offers this once, early; keep it for the "Install" button.
  window.addEventListener("beforeinstallprompt", (e) => {
    e.preventDefault();
    setPrompt(e as InstallPrompt);
  });
  window.addEventListener("appinstalled", () => setPrompt(null));
  if ("serviceWorker" in navigator) {
    navigator.serviceWorker.register("/sw.js").catch(() => {
      // no service worker: the website works as before, without notifications
    });
  }
}
