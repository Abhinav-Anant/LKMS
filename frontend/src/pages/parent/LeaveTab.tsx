import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState, type FormEvent } from "react";

import { Field } from "@/components/Field";
import { ErrorNote, Panel } from "@/components/Panel";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { toast } from "@/hooks/use-toast";
import { ApiError, api } from "@/lib/api";
import { formatDate, todayISO } from "@/lib/labels";
import type { LeaveRequest } from "@/lib/types";

export function LeaveTab({ id }: { id: string }) {
  const queryClient = useQueryClient();
  const key = ["parent-leave", id];
  const list = useQuery({ queryKey: key, queryFn: () => api.get<LeaveRequest[]>(`/parent/children/${id}/leave/`) });
  const refresh = () => void queryClient.invalidateQueries({ queryKey: key });
  const [fieldErrors, setFieldErrors] = useState<Record<string, string[]>>({});
  const create = useMutation({
    mutationFn: (body: Record<string, unknown>) => api.post<LeaveRequest>(`/parent/children/${id}/leave/`, body),
    onSuccess: () => {
      refresh();
      setFieldErrors({});
      toast({ title: "Request sent to the school" });
    },
    onError: (err) => setFieldErrors(err instanceof ApiError ? err.fieldErrors : {}),
  });
  const cancel = useMutation({
    mutationFn: (leaveId: number) => api.post<LeaveRequest>(`/parent/children/${id}/leave/${leaveId}/cancel/`, {}),
    onSuccess: refresh,
  });

  function submit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const form = e.currentTarget;
    const data = new FormData(form);
    create.mutate(
      { start_date: data.get("start_date"), end_date: data.get("end_date") || data.get("start_date"), reason: data.get("reason") },
      { onSuccess: () => form.reset() },
    );
  }

  return (
    <div className="space-y-4">
      <Panel title="Ask for leave">
        <form onSubmit={submit} className="grid gap-3 sm:grid-cols-2">
          <Field label="First day" required error={fieldErrors.start_date}>
            <Input type="date" name="start_date" defaultValue={todayISO()} />
          </Field>
          <Field label="Last day" hint="Leave empty for one day" error={fieldErrors.end_date}>
            <Input type="date" name="end_date" />
          </Field>
          <Field label="Reason" required className="sm:col-span-2" error={fieldErrors.reason}>
            <Input name="reason" maxLength={300} />
          </Field>
          <div className="space-y-2 sm:col-span-2">
            <ErrorNote error={create.error} />
            <Button type="submit" disabled={create.isPending}>{create.isPending ? "Sending…" : "Send request"}</Button>
          </div>
        </form>
      </Panel>
      <ErrorNote error={list.error ?? cancel.error} />
      <ul className="space-y-3">
        {list.data?.map((r) => (
          <li key={r.id} className="space-y-1 rounded-lg border bg-background p-4">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <span className="font-medium">
                {formatDate(r.start_date)}{r.end_date !== r.start_date && ` to ${formatDate(r.end_date)}`}
              </span>
              <Badge variant={r.status === "approved" ? "default" : "outline"}>{r.status_label}</Badge>
            </div>
            <p className="text-sm">{r.reason}</p>
            {r.decision_note && <p className="text-sm text-muted-foreground">School: {r.decision_note}</p>}
            {(r.status === "pending" || (r.status === "approved" && r.start_date > todayISO())) && (
              <Button variant="ghost" size="sm" className="text-destructive" disabled={cancel.isPending}
                onClick={() => window.confirm("Cancel this leave request?") && cancel.mutate(r.id)}>
                Cancel request
              </Button>
            )}
          </li>
        ))}
        {list.data?.length === 0 && <li className="rounded-lg border bg-background p-6 text-center text-muted-foreground">No leave requests yet.</li>}
      </ul>
    </div>
  );
}
