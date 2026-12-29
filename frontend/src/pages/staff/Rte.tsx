import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState, type FormEvent } from "react";
import { Link } from "react-router-dom";

import { Field, NativeSelect } from "@/components/Field";
import { ErrorNote, Panel } from "@/components/Panel";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { toast } from "@/hooks/use-toast";
import { useSessions } from "@/lib/academics";
import { api } from "@/lib/api";
import { useAuth } from "@/lib/auth";
import { formatDate, formatMoney, todayISO } from "@/lib/labels";

import { downloadFile, type RteClaim, type RteRow, type RteSummary } from "./records/api";

function useRefresh() {
  const queryClient = useQueryClient();
  return (title: string) => {
    void queryClient.invalidateQueries({ queryKey: ["rte"] });
    toast({ title });
  };
}

export default function Rte() {
  const { can } = useAuth();
  const sessions = useSessions();
  const [picked, setPicked] = useState("");
  const summary = useQuery({
    queryKey: ["rte", picked],
    queryFn: () => api.get<RteSummary>("/rte/summary/", { session: picked }),
  });
  const data = summary.data;
  const exportSheet = useMutation({
    mutationFn: () => downloadFile(`/rte/export/?session=${data?.session}`, `rte-${data?.session_name}.xlsx`),
  });
  const total = (key: "claimed" | "received") => (data?.rows ?? []).reduce((sum, r) => sum + Number(r[key]), 0);

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-2xl font-bold">RTE students</h1>
        <p className="text-sm text-muted-foreground">
          Children studying free under the Right to Education Act. No fee invoices are raised for them. Add a child from their
          student page.
        </p>
      </div>
      <div className="flex flex-wrap items-end gap-3">
        <Field label="Session" required className="w-48">
          <NativeSelect value={picked || String(data?.session ?? "")} onChange={(e) => setPicked(e.target.value)}>
            {sessions.data?.map((s) => <option key={s.id} value={s.id}>{s.name}</option>)}
          </NativeSelect>
        </Field>
        <Button variant="outline" onClick={() => exportSheet.mutate()} disabled={!data || exportSheet.isPending}>
          Download claim list (Excel)
        </Button>
      </div>
      <ErrorNote error={summary.error ?? exportSheet.error} />
      {data && can("rte.manage") && <Rate key={`${data.session}-${data.unit_cost}`} summary={data} />}
      {data && (
        <p className="text-sm">
          <span className="font-medium">{data.rows.length}</span> {data.rows.length === 1 ? "child" : "children"} · claimed {formatMoney(total("claimed"))} · received{" "}
          {formatMoney(total("received"))}
        </p>
      )}
      <ul className="space-y-2">
        {data?.rows.map((row) => <Row key={row.id} row={row} session={data.session} manage={can("rte.manage")} />)}
        {data?.rows.length === 0 && (
          <li className="rounded-lg border bg-background p-6 text-center text-muted-foreground">No RTE students in this session.</li>
        )}
      </ul>
    </div>
  );
}

function Rate({ summary }: { summary: RteSummary }) {
  const refresh = useRefresh();
  const [value, setValue] = useState(summary.unit_cost ?? "");
  const save = useMutation({
    mutationFn: () => api.put("/rte/rate/", { session: summary.session, unit_cost: value }),
    onSuccess: () => refresh("Saved"),
  });
  return (
    <Panel title={`Government amount per child, ${summary.session_name}`}>
      <form className="flex flex-wrap items-end gap-2" onSubmit={(e) => { e.preventDefault(); save.mutate(); }}>
        <Field label="Rupees a year" required hint="From this session's government order. A claim is never more than the class's own fee.">
          <Input type="number" min="1" step="0.01" value={value} onChange={(e) => setValue(e.target.value)} />
        </Field>
        <Button type="submit" disabled={!value || save.isPending}>Save amount</Button>
      </form>
      <ErrorNote error={save.error} />
    </Panel>
  );
}

function Row({ row, session, manage }: { row: RteRow; session: number; manage: boolean }) {
  const [adding, setAdding] = useState(false);
  return (
    <li className="space-y-2 rounded-lg border bg-background p-3">
      <div className="flex flex-wrap items-start justify-between gap-2">
        <div>
          <p className="font-medium">
            <Link to={`/staff/students/${row.student}`} className="underline-offset-4 hover:underline">{row.student_name}</Link>
            <span className="font-normal text-muted-foreground"> · Adm. no. {row.admission_number} · {row.class_label || "not enrolled"}</span>
          </p>
          <p className="text-sm text-muted-foreground">
            {row.application_reference ? `RTE no. ${row.application_reference} · ` : ""}
            Joined {row.entry_class_name}, {row.entry_session_name} · present {row.days_present} of {row.days_marked} days
          </p>
          <p className="text-sm">
            Claimable {row.entitlement ? formatMoney(row.entitlement) : "not known yet"} · claimed {formatMoney(row.claimed)} ·
            received {formatMoney(row.received)}
          </p>
          {!row.is_open && <p className="text-sm text-muted-foreground">Seat ended {formatDate(row.ended_on)}: {row.end_reason}</p>}
          {row.past_last_free_class && (
            <p className="text-sm font-medium text-destructive">Past Class 8. End the seat on the student page so fees start again.</p>
          )}
          {Number(row.unpaid_invoices) > 0 && (
            <p className="text-sm font-medium text-destructive">
              Has unpaid invoices of {formatMoney(row.unpaid_invoices)} in Fees. Cancel them if they should not be charged.
            </p>
          )}
        </div>
        {manage && <Button size="sm" variant="outline" onClick={() => setAdding(!adding)}>Record a claim</Button>}
      </div>
      {adding && <NewClaim row={row} session={session} done={() => setAdding(false)} />}
      {row.claims.length > 0 && (
        <ul className="divide-y border-t text-sm">
          {row.claims.map((claim) => <Claim key={claim.id} claim={claim} manage={manage} />)}
        </ul>
      )}
    </li>
  );
}

function NewClaim({ row, session, done }: { row: RteRow; session: number; done: () => void }) {
  const refresh = useRefresh();
  const save = useMutation({
    mutationFn: (form: Record<string, unknown>) => api.post("/rte/claims/", { ...form, seat: row.id, session }),
    onSuccess: () => { refresh("Claim recorded"); done(); },
  });
  const next = Math.max(0, ...row.claims.map((c) => c.instalment)) + 1;
  function submit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    save.mutate(Object.fromEntries(new FormData(e.currentTarget)));
  }
  return (
    <form onSubmit={submit} className="grid gap-2 border-t pt-2 sm:grid-cols-4">
      <Field label="Instalment" required><Input name="instalment" type="number" min="1" defaultValue={next} /></Field>
      <Field label="Amount claimed" required><Input name="claimed_amount" type="number" min="0.01" step="0.01" /></Field>
      <Field label="Claimed on" required><Input name="claimed_on" type="date" defaultValue={todayISO()} /></Field>
      <Field label="Bill or portal reference"><Input name="reference" maxLength={100} /></Field>
      <div className="sm:col-span-4">
        <ErrorNote error={save.error} />
        <Button type="submit" size="sm" disabled={save.isPending}>Save claim</Button>
      </div>
    </form>
  );
}

function Claim({ claim, manage }: { claim: RteClaim; manage: boolean }) {
  const refresh = useRefresh();
  const [open, setOpen] = useState(false);
  const save = useMutation({
    mutationFn: (form: Record<string, unknown>) => api.patch(`/rte/claims/${claim.id}/`, form),
    onSuccess: () => { refresh("Saved"); setOpen(false); },
  });
  const remove = useMutation({
    mutationFn: () => api.delete(`/rte/claims/${claim.id}/`),
    onSuccess: () => refresh("Claim removed"),
  });
  return (
    <li className="space-y-2 py-2">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <span>
          Instalment {claim.instalment}: {formatMoney(claim.claimed_amount)} on {formatDate(claim.claimed_on)}
          {claim.reference && ` (${claim.reference})`}
          {claim.received_amount !== null
            ? ` · received ${formatMoney(claim.received_amount)} on ${formatDate(claim.received_on)}`
            : " · waiting for payment"}
        </span>
        {manage && (
          <span className="flex gap-1">
            <Button size="sm" variant="ghost" onClick={() => setOpen(!open)}>Money received</Button>
            {claim.received_amount === null && (
              <Button size="sm" variant="ghost" disabled={remove.isPending}
                onClick={() => window.confirm("Remove this claim?") && remove.mutate()}>Remove</Button>
            )}
          </span>
        )}
      </div>
      {open && (
        <form className="flex flex-wrap items-end gap-2" onSubmit={(e) => { e.preventDefault(); save.mutate(Object.fromEntries(new FormData(e.currentTarget))); }}>
          <Field label="Amount received" required>
            <Input name="received_amount" type="number" min="0" step="0.01" defaultValue={claim.received_amount ?? claim.claimed_amount} />
          </Field>
          <Field label="Received on" required><Input name="received_on" type="date" defaultValue={claim.received_on ?? todayISO()} /></Field>
          <Button type="submit" size="sm" disabled={save.isPending}>Save</Button>
        </form>
      )}
      <ErrorNote error={save.error ?? remove.error} />
    </li>
  );
}
