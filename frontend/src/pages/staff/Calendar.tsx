import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState, type FormEvent } from "react";

import { CalendarList } from "@/components/CalendarList";
import { Field, NativeSelect } from "@/components/Field";
import { ErrorNote, Panel } from "@/components/Panel";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { toast } from "@/hooks/use-toast";
import { ApiError, api } from "@/lib/api";
import { useAuth } from "@/lib/auth";
import type { CalendarEntry } from "@/lib/types";

export default function Calendar() {
  const { can } = useAuth();
  const manage = can("calendar.manage");
  const queryClient = useQueryClient();
  const entries = useQuery({ queryKey: ["calendar"], queryFn: () => api.get<CalendarEntry[]>("/calendar/") });
  const [kind, setKind] = useState("holiday");
  const [fieldErrors, setFieldErrors] = useState<Record<string, string[]>>({});
  const refresh = () => void queryClient.invalidateQueries({ queryKey: ["calendar"] });

  const create = useMutation({
    mutationFn: (body: Record<string, unknown>) => api.post<CalendarEntry>("/calendar/", body),
    onSuccess: () => {
      refresh();
      setFieldErrors({});
      toast({ title: "Added to the calendar" });
    },
    onError: (err) => setFieldErrors(err instanceof ApiError ? err.fieldErrors : {}),
  });
  const remove = useMutation({ mutationFn: (id: number) => api.delete(`/calendar/${id}/`), onSuccess: refresh });

  function submit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const form = e.currentTarget;
    const data = new FormData(form);
    create.mutate(
      {
        title: data.get("title"),
        kind,
        start_date: data.get("start_date"),
        end_date: data.get("end_date") || undefined,
        students_only: kind === "holiday" && data.get("students_only") === "on",
        description: data.get("description"),
      },
      { onSuccess: () => form.reset() },
    );
  }

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">School calendar</h1>
      {manage && (
        <Panel title="Add a holiday or event">
          <form onSubmit={submit} className="grid gap-3 sm:grid-cols-2">
            <Field label="Name" required error={fieldErrors.title}>
              <Input name="title" maxLength={100} />
            </Field>
            <Field label="Type" required>
              <NativeSelect value={kind} onChange={(e) => setKind(e.target.value)}>
                <option value="holiday">Holiday (school closed)</option>
                <option value="event">Event (school open)</option>
              </NativeSelect>
            </Field>
            <Field label="First day" required error={fieldErrors.start_date}>
              <Input type="date" name="start_date" />
            </Field>
            <Field label="Last day" hint="Leave empty for a single day" error={fieldErrors.end_date}>
              <Input type="date" name="end_date" />
            </Field>
            <Field label="Details" className="sm:col-span-2" error={fieldErrors.description}>
              <Input name="description" maxLength={300} />
            </Field>
            {kind === "holiday" && (
              <label className="flex items-center gap-2 text-sm sm:col-span-2">
                <input type="checkbox" name="students_only" className="h-4 w-4 accent-primary" />
                Holiday for students only (staff still come in)
              </label>
            )}
            <div className="space-y-2 sm:col-span-2">
              <ErrorNote error={create.error} />
              <Button type="submit" disabled={create.isPending}>{create.isPending ? "Adding…" : "Add"}</Button>
            </div>
          </form>
          <p className="text-sm text-muted-foreground">
            Sundays are always off. Attendance cannot be marked on a holiday. Parents see this calendar in their portal.
          </p>
        </Panel>
      )}
      <ErrorNote error={entries.error ?? remove.error} />
      {entries.data && (
        <CalendarList
          entries={entries.data}
          action={manage ? (entry) => (
            <Button variant="ghost" size="sm" className="text-destructive" disabled={remove.isPending}
              onClick={() => window.confirm(`Remove "${entry.title}"?`) && remove.mutate(entry.id)}>
              Remove
            </Button>
          ) : undefined}
        />
      )}
    </div>
  );
}
