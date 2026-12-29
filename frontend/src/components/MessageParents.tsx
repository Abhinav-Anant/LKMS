import { useMutation, useQueryClient } from "@tanstack/react-query";
import { useState, type FormEvent } from "react";

import { Field } from "@/components/Field";
import { ErrorNote } from "@/components/Panel";
import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";
import { toast } from "@/hooks/use-toast";
import { api } from "@/lib/api";
import type { SendResult } from "@/lib/types";

export type Audience =
  | { audience: "student"; student: number }
  | { audience: "sections"; sections: number[] }
  | { audience: "school" };

/** Write a WhatsApp message, check who gets it and how it reads, then send. */
export function MessageParents({ to }: { to: Audience }) {
  const queryClient = useQueryClient();
  const [message, setMessage] = useState("");
  const body = { ...to, message };
  const key = JSON.stringify(body);
  const preview = useMutation({
    mutationFn: async () => ({ key, result: await api.post<SendResult>("/whatsapp/send/", { ...body, dry_run: true }) }),
  });
  const send = useMutation({
    mutationFn: () => api.post<SendResult>("/whatsapp/send/", body),
    onSuccess: (r) => {
      toast({ title: `${r.queued} message${r.queued === 1 ? "" : "s"} waiting to be sent` });
      setMessage("");
      preview.reset();
      void queryClient.invalidateQueries({ queryKey: ["whatsapp-messages"] });
      void queryClient.invalidateQueries({ queryKey: ["whatsapp-status"] });
    },
  });
  // A preview only counts while the message and the people chosen are unchanged.
  const seen = preview.data?.key === key ? preview.data.result : null;
  const nothingChosen = to.audience === "sections" && to.sections.length === 0;

  function submit(e: FormEvent) {
    e.preventDefault();
    preview.mutate();
  }

  return (
    <form onSubmit={submit} className="space-y-3">
      <Field label="Message" required hint="It opens with the child's name. To place the name yourself, write {ward}; {first_name} and {class} also work.">
        <Textarea value={message} maxLength={1000} rows={4} onChange={(e) => setMessage(e.target.value)} />
      </Field>
      <Button type="submit" variant="outline" disabled={!message.trim() || nothingChosen || preview.isPending}>Preview</Button>
      <ErrorNote error={preview.error ?? send.error} />
      {seen && (
        <div className="space-y-2 rounded-md border p-3 text-sm">
          <p className="font-medium">
            {seen.recipients} message{seen.recipients === 1 ? "" : "s"}, about {seen.minutes} minute{seen.minutes === 1 ? "" : "s"} to send.
            {seen.opted_out > 0 && ` ${seen.opted_out} opted out.`}
            {seen.no_phone > 0 && ` ${seen.no_phone} have no mobile number.`}
          </p>
          {seen.sample && <p className="whitespace-pre-line rounded bg-muted p-2">{seen.sample}</p>}
          {seen.recipients > 50 && (
            <p className="text-amber-800">WhatsApp can block a number that sends many messages at once. Send large messages only when needed.</p>
          )}
          <Button type="button" disabled={seen.recipients === 0 || send.isPending}
            onClick={() => window.confirm(`Send ${seen.recipients} WhatsApp message(s)? This cannot be undone.`) && send.mutate()}>
            Send
          </Button>
        </div>
      )}
    </form>
  );
}
