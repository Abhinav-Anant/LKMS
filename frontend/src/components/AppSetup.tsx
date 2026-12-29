import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Bell, Download } from "lucide-react";
import { useSyncExternalStore } from "react";

import { ErrorNote } from "@/components/Panel";
import { Button } from "@/components/ui/button";
import { getInstallPrompt, isIos, isStandalone, onInstallPrompt } from "@/lib/pwa";
import { disablePush, enablePush, pushSupported, syncPush } from "@/lib/push";

const KEY = ["parent-push"];

/** Parent portal card: put the school's app on the home screen and turn notifications on. */
export function AppSetup() {
  const queryClient = useQueryClient();
  const prompt = useSyncExternalStore(onInstallPrompt, getInstallPrompt);
  const supported = pushSupported();
  const on = useQuery({ queryKey: KEY, queryFn: syncPush, enabled: supported, staleTime: Infinity });
  const toggle = useMutation({
    mutationFn: (turnOn: boolean) => (turnOn ? enablePush() : disablePush()),
    onSettled: () => queryClient.invalidateQueries({ queryKey: KEY }),
  });
  const installed = isStandalone();
  // iPhones allow notifications only after the app is on the home screen.
  const needsHomeScreen = isIos() && !installed;
  if (!supported && !needsHomeScreen && !prompt) return null;

  return (
    <div className="space-y-3 rounded-lg border bg-background p-4">
      <div>
        <p className="font-medium">School app on this phone</p>
        <p className="text-sm text-muted-foreground">
          Get fee reminders, absence alerts and notices as notifications, and open the portal from your home screen.
        </p>
      </div>
      {needsHomeScreen && (
        <p className="rounded-md bg-muted p-3 text-sm">
          On iPhone or iPad: tap <strong>Share</strong>, then <strong>Add to Home Screen</strong>. Open the new icon,
          sign in and turn notifications on there.
        </p>
      )}
      <div className="flex flex-wrap gap-2">
        {prompt && !installed && (
          <Button variant="outline" onClick={() => void prompt.prompt()}>
            <Download className="mr-1 h-4 w-4" aria-hidden="true" />
            Install app
          </Button>
        )}
        {supported && !needsHomeScreen && (
          <Button variant={on.data ? "outline" : "default"} disabled={toggle.isPending} onClick={() => toggle.mutate(!on.data)}>
            <Bell className="mr-1 h-4 w-4" aria-hidden="true" />
            {on.data ? "Turn notifications off" : "Turn notifications on"}
          </Button>
        )}
      </div>
      {on.data && <p role="status" className="text-sm">Notifications are on for this device.</p>}
      <ErrorNote error={toggle.error ?? on.error} />
    </div>
  );
}
