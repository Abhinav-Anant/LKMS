import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useEffect, useState, type FormEvent } from "react";

import { Field, NativeSelect } from "@/components/Field";
import { ErrorNote, Panel } from "@/components/Panel";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { toast } from "@/hooks/use-toast";
import { api } from "@/lib/api";
import { formatDate, todayISO } from "@/lib/labels";

import { STATUS_LABELS, type Member, type MonthRow, type Register as RegisterData, type StaffStatus } from "./api";

const STATUSES = Object.keys(STATUS_LABELS) as StaffStatus[];

export function Register() {
  const queryClient = useQueryClient();
  const [date, setDate] = useState(todayISO());
  const [marks, setMarks] = useState<Record<number, StaffStatus | "">>({});
  const [notes, setNotes] = useState<Record<number, string>>({});
  const register = useQuery({ queryKey: ["staff-register", date], queryFn: () => api.get<RegisterData>("/staff/register/", { date }) });

  useEffect(() => {
    if (!register.data) return;
    // An approved leave is filled in already, so it only needs saving.
    setMarks(Object.fromEntries(register.data.rows.map((r) => [r.staff, r.status ?? r.suggested ?? ""])));
    setNotes(Object.fromEntries(register.data.rows.map((r) => [r.staff, r.note])));
  }, [register.data]);

  const save = useMutation({
    mutationFn: () =>
      api.post<RegisterData>("/staff/register/", {
        date,
        records: Object.entries(marks).filter(([, s]) => s).map(([staff, status]) => ({ staff: Number(staff), status, note: notes[Number(staff)] ?? "" })),
      }),
    onSuccess: (data) => {
      queryClient.setQueryData(["staff-register", date], data);
      void queryClient.invalidateQueries({ queryKey: ["substitutes"] });
      void queryClient.invalidateQueries({ queryKey: ["staff-month"] });
      toast({ title: "Staff attendance saved", description: formatDate(date) });
    },
  });

  const rows = register.data?.rows ?? [];
  const editable = Boolean(register.data?.can_edit);
  const missing = rows.filter((r) => !marks[r.staff]).length;

  return (
    <div className="space-y-6">
      <Panel title="Daily register" actions={
        <Input type="date" aria-label="Date" value={date} max={todayISO()} onChange={(e) => e.target.value && setDate(e.target.value)} className="w-44" />
      }>
        <ErrorNote error={register.error} />
        {register.data && !register.data.working_day && <p className="text-sm text-muted-foreground">The school is closed on this date.</p>}
        {register.data && register.data.working_day && (
          <p className="text-sm text-muted-foreground">
            {register.data.marked ? "Saved." : "Not marked yet."} {rows.length} staff{missing ? ` · ${missing} not marked` : ""}
          </p>
        )}
        {editable && (
          <Button variant="outline" size="sm" onClick={() => setMarks((m) => Object.fromEntries(rows.map((r) => [r.staff, m[r.staff] || "present"])))}>
            Mark the rest present
          </Button>
        )}
        <ul className="divide-y">
          {rows.map((r) => (
            <li key={r.staff} className="flex flex-wrap items-center justify-between gap-2 py-2">
              <div>
                <span className="font-medium">{r.name}</span> <span className="text-sm text-muted-foreground">{r.job_title}</span>
                {r.leave && <Badge variant="outline" className="ml-2">Approved: {r.leave}</Badge>}
              </div>
              <div className="flex flex-wrap gap-2">
                <Input aria-label={`Note for ${r.name}`} placeholder="Note" maxLength={200} className="h-9 w-40" disabled={!editable}
                  value={notes[r.staff] ?? ""} onChange={(e) => setNotes((n) => ({ ...n, [r.staff]: e.target.value }))} />
                <NativeSelect aria-label={`Attendance of ${r.name}`} className="h-9 w-36" disabled={!editable}
                  value={marks[r.staff] ?? ""} onChange={(e) => setMarks((m) => ({ ...m, [r.staff]: e.target.value as StaffStatus | "" }))}>
                  <option value="">Not marked</option>
                  {STATUSES.map((s) => <option key={s} value={s}>{STATUS_LABELS[s]}</option>)}
                </NativeSelect>
              </div>
            </li>
          ))}
        </ul>
        <ErrorNote error={save.error} />
        {editable && (
          <Button onClick={() => save.mutate()} disabled={save.isPending || missing === rows.length}>
            {save.isPending ? "Saving…" : "Save attendance"}
          </Button>
        )}
      </Panel>
      <MonthSummary />
      <Helpers />
    </div>
  );
}

function MonthSummary() {
  const [month, setMonth] = useState(todayISO().slice(0, 7));
  const rows = useQuery({ queryKey: ["staff-month", month], queryFn: () => api.get<MonthRow[]>("/staff/month/", { month }) });
  return (
    <Panel title="Monthly summary" actions={
      <Input type="month" aria-label="Month" value={month} onChange={(e) => e.target.value && setMonth(e.target.value)} className="w-44" />
    }>
      <ErrorNote error={rows.error} />
      <div className="overflow-x-auto">
        <table className="w-full text-sm">
          <thead className="text-left text-muted-foreground">
            <tr>
              <th className="p-2">Name</th>
              {STATUSES.map((s) => <th key={s} className="p-2">{STATUS_LABELS[s]}</th>)}
              <th className="p-2">Days worked</th>
            </tr>
          </thead>
          <tbody>
            {rows.data?.map((r) => (
              <tr key={r.staff} className="border-t">
                <td className="p-2 font-medium">{r.name}</td>
                {STATUSES.map((s) => <td key={s} className="p-2">{r[s]}</td>)}
                <td className="p-2 font-semibold">{r.days_worked}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className="text-xs text-muted-foreground">Late counts as a full day worked, half day as half.</p>
    </Panel>
  );
}

function Helpers() {
  const queryClient = useQueryClient();
  const members = useQuery({ queryKey: ["staff-members"], queryFn: () => api.get<Member[]>("/staff/members/") });
  const save = useMutation({
    mutationFn: ({ id, ...body }: Partial<Member>) =>
      id ? api.patch<Member>(`/staff/members/${id}/`, body) : api.post<Member>("/staff/members/", body),
    onSuccess: () => {
      for (const key of ["staff-members", "staff-register", "staff-month"]) void queryClient.invalidateQueries({ queryKey: [key] });
    },
  });

  function add(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const form = e.currentTarget;
    const f = new FormData(form);
    save.mutate({ name: String(f.get("name")), job_title: String(f.get("job_title")) }, { onSuccess: () => form.reset() });
  }

  return (
    <Panel title="Who is on the register">
      <p className="text-sm text-muted-foreground">Everyone with a staff login is listed. Add helpers who do not sign in, such as a peon, driver or ayah.</p>
      <form onSubmit={add} className="grid gap-3 sm:grid-cols-3 sm:items-end">
        <Field label="Name" required><Input name="name" maxLength={150} /></Field>
        <Field label="Job"><Input name="job_title" maxLength={60} /></Field>
        <Button type="submit" disabled={save.isPending}>Add helper</Button>
      </form>
      <ErrorNote error={members.error ?? save.error} />
      <ul className="divide-y">
        {members.data?.map((m) => (
          <li key={m.id} className="flex items-center justify-between gap-2 py-2">
            <span>
              {m.name} <span className="text-sm text-muted-foreground">{m.job_title}</span>
              {!m.on_register && <Badge variant="outline" className="ml-2">Removed</Badge>}
            </span>
            <Button variant="outline" size="sm" disabled={save.isPending} onClick={() => save.mutate({ id: m.id, on_register: !m.on_register })}>
              {m.on_register ? "Remove" : "Put back"}
            </Button>
          </li>
        ))}
      </ul>
    </Panel>
  );
}
