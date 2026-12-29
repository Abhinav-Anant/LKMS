import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState, type FormEvent } from "react";

import { Field, NativeSelect } from "@/components/Field";
import { ErrorNote, Panel } from "@/components/Panel";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { toast } from "@/hooks/use-toast";
import { api } from "@/lib/api";
import { useAuth } from "@/lib/auth";
import { formatDate, todayISO } from "@/lib/labels";

import type { Balance, Leave, LeaveType, Member } from "./api";
import { MyCovers } from "./MyCovers";

const STATUS_TEXT: Record<Leave["status"], string> = {
  pending: "Waiting for approval",
  approved: "Approved",
  rejected: "Not approved",
  cancelled: "Cancelled",
};

function useLeaveRefresh() {
  const queryClient = useQueryClient();
  return () => {
    for (const key of ["leave", "leave-balances", "staff-register", "substitutes"]) {
      void queryClient.invalidateQueries({ queryKey: [key] });
    }
  };
}

const dates = (l: Leave) =>
  l.half_day ? `${formatDate(l.start_date)} (half day)` : l.start_date === l.end_date ? formatDate(l.start_date) : `${formatDate(l.start_date)} to ${formatDate(l.end_date)}`;

export function MyLeave() {
  const { can } = useAuth();
  const refresh = useLeaveRefresh();
  const types = useQuery({ queryKey: ["leave-types"], queryFn: () => api.get<LeaveType[]>("/staff/leave-types/") });
  const balances = useQuery({ queryKey: ["leave-balances", "me"], queryFn: () => api.get<Balance[]>("/staff/leave/balances/") });
  const leave = useQuery({ queryKey: ["leave", "mine"], queryFn: () => api.get<Leave[]>("/staff/leave/") });
  // The principal and admin can also enter leave for someone else, such as a helper with no login.
  const onBehalf = can("leave.approve") && can("staff_attendance.manage");
  const members = useQuery({ queryKey: ["staff-members"], queryFn: () => api.get<Member[]>("/staff/members/"), enabled: onBehalf });
  const [halfDay, setHalfDay] = useState(false);
  const [start, setStart] = useState(todayISO());

  const apply = useMutation({
    mutationFn: (body: Record<string, unknown>) => api.post<Leave>("/staff/leave/", body),
    onSuccess: (data) => {
      toast({ title: "Leave requested", description: `${data.staff_name}, ${dates(data)}` });
      refresh();
    },
  });
  const cancel = useMutation({
    mutationFn: (id: number) => api.post<Leave>(`/staff/leave/${id}/cancel/`),
    onSuccess: refresh,
  });

  function submit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const form = e.currentTarget;
    const f = new FormData(form);
    const staff = f.get("staff");
    apply.mutate(
      {
        leave_type: Number(f.get("leave_type")),
        start_date: start,
        end_date: halfDay ? start : f.get("end_date") || start,
        half_day: halfDay,
        reason: f.get("reason"),
        ...(staff ? { staff: Number(staff) } : {}),
      },
      { onSuccess: () => form.reset() },
    );
  }

  return (
    <div className="space-y-6">
      <MyCovers />
      <Panel title="My leave this session">
        <ErrorNote error={balances.error} />
        <ul className="grid gap-3 sm:grid-cols-3">
          {balances.data?.map((b) => (
            <li key={b.leave_type} className="rounded-md border p-3">
              <span className="block text-sm text-muted-foreground">{b.name}</span>
              <span className="text-xl font-semibold">{b.remaining === null ? `${b.used} taken` : `${b.remaining} left`}</span>
              <span className="block text-sm text-muted-foreground">
                {b.allowed !== null && `${b.used} of ${b.allowed} taken`}
                {b.pending > 0 && ` · ${b.pending} waiting`}
              </span>
            </li>
          ))}
        </ul>
      </Panel>

      <Panel title="Apply for leave">
        <form onSubmit={submit} className="grid gap-3 sm:grid-cols-2">
          {onBehalf && (
            <Field label="For" hint="Leave as it is to apply for yourself">
              <NativeSelect name="staff" defaultValue="">
                <option value="">Myself</option>
                {members.data?.filter((m) => m.on_register).map((m) => <option key={m.id} value={m.id}>{m.name}</option>)}
              </NativeSelect>
            </Field>
          )}
          <Field label="Type of leave" required>
            <NativeSelect name="leave_type">
              {types.data?.filter((t) => t.is_active).map((t) => <option key={t.id} value={t.id}>{t.name}</option>)}
            </NativeSelect>
          </Field>
          <Field label="From" required>
            <Input type="date" value={start} onChange={(e) => e.target.value && setStart(e.target.value)} />
          </Field>
          {!halfDay && (
            <Field label="To" hint="Leave empty for one day">
              <Input name="end_date" type="date" min={start} />
            </Field>
          )}
          <Field label="Reason" required className="sm:col-span-2"><Input name="reason" maxLength={300} /></Field>
          <label className="flex items-center gap-2 text-sm">
            <input type="checkbox" checked={halfDay} onChange={(e) => setHalfDay(e.target.checked)} className="h-4 w-4 accent-primary" />
            Half day only
          </label>
          <div className="sm:col-span-2">
            <ErrorNote error={apply.error} />
            <Button type="submit" disabled={apply.isPending}>{apply.isPending ? "Sending…" : "Send request"}</Button>
          </div>
        </form>
      </Panel>

      <Panel title="My requests">
        <ErrorNote error={leave.error ?? cancel.error} />
        {leave.data?.length === 0 && <p className="text-sm text-muted-foreground">No leave requested yet.</p>}
        <ul className="divide-y">
          {leave.data?.map((l) => (
            <li key={l.id} className="flex flex-wrap items-center justify-between gap-2 py-3">
              <div>
                <span className="font-medium">{dates(l)}</span> · {l.leave_type_name} · {l.days} day{l.days === 1 ? "" : "s"}
                <span className="block text-sm text-muted-foreground">
                  {l.reason}
                  {l.decision_note && ` · Reply: ${l.decision_note}`}
                </span>
              </div>
              <div className="flex items-center gap-2">
                <Badge variant={l.status === "rejected" ? "destructive" : "outline"}>{STATUS_TEXT[l.status]}</Badge>
                {(l.status === "pending" || (l.status === "approved" && (can("leave.approve") || l.start_date > todayISO()))) && (
                  <Button variant="outline" size="sm" disabled={cancel.isPending}
                    onClick={() => window.confirm("Cancel this leave request?") && cancel.mutate(l.id)}>
                    Cancel
                  </Button>
                )}
              </div>
            </li>
          ))}
        </ul>
      </Panel>
    </div>
  );
}

export function LeaveRequests() {
  const refresh = useLeaveRefresh();
  const { can } = useAuth();
  const [status, setStatus] = useState("pending");
  const leave = useQuery({
    queryKey: ["leave", "all", status],
    queryFn: () => api.get<Leave[]>("/staff/leave/", { all: 1, ...(status ? { status } : {}) }),
  });
  const decide = useMutation({
    mutationFn: ({ id, ...body }: { id: number; approve: boolean; note: string }) => api.post<Leave>(`/staff/leave/${id}/decide/`, body),
    onSuccess: refresh,
  });
  const cancel = useMutation({ mutationFn: (id: number) => api.post<Leave>(`/staff/leave/${id}/cancel/`), onSuccess: refresh });

  return (
    <div className="space-y-6">
      <Panel title="Leave requests" actions={
        <NativeSelect aria-label="Show" value={status} onChange={(e) => setStatus(e.target.value)} className="h-9 w-52">
          <option value="pending">Waiting for approval</option>
          <option value="approved">Approved</option>
          <option value="">All</option>
        </NativeSelect>
      }>
        <ErrorNote error={leave.error ?? decide.error ?? cancel.error} />
        {leave.data?.length === 0 && <p className="text-sm text-muted-foreground">Nothing here.</p>}
        <ul className="divide-y">
          {leave.data?.map((l) => (
            <li key={l.id} className="space-y-2 py-3">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div>
                  <span className="font-medium">{l.staff_name}</span> · {dates(l)} · {l.leave_type_name} · {l.days} day{l.days === 1 ? "" : "s"}
                  <span className="block text-sm text-muted-foreground">{l.reason}</span>
                </div>
                <Badge variant="outline">{STATUS_TEXT[l.status]}</Badge>
              </div>
              {l.status === "pending" && (
                <>
                  <BalanceLine leave={l} />
                  <form className="flex flex-wrap items-center gap-2" onSubmit={(e) => e.preventDefault()}>
                    <Input name="note" aria-label={`Reply to ${l.staff_name}`} placeholder="Reply (optional)" maxLength={200} className="h-9 w-64" />
                    <Button size="sm" disabled={decide.isPending}
                      onClick={(e) => decide.mutate({ id: l.id, approve: true, note: String(new FormData(e.currentTarget.form!).get("note")) })}>
                      Approve
                    </Button>
                    <Button size="sm" variant="outline" disabled={decide.isPending}
                      onClick={(e) => decide.mutate({ id: l.id, approve: false, note: String(new FormData(e.currentTarget.form!).get("note")) })}>
                      Refuse
                    </Button>
                  </form>
                </>
              )}
              {l.status === "approved" && can("leave.approve") && (
                <Button variant="outline" size="sm" disabled={cancel.isPending}
                  onClick={() => window.confirm(`Cancel this leave for ${l.staff_name}?`) && cancel.mutate(l.id)}>
                  Cancel leave
                </Button>
              )}
            </li>
          ))}
        </ul>
      </Panel>
      <LeaveTypes />
    </div>
  );
}

function BalanceLine({ leave }: { leave: Leave }) {
  const balances = useQuery({
    queryKey: ["leave-balances", leave.staff],
    queryFn: () => api.get<Balance[]>("/staff/leave/balances/", { staff: leave.staff }),
  });
  const b = balances.data?.find((x) => x.leave_type === leave.leave_type);
  if (!b || b.remaining === null) return null;
  const over = b.remaining < leave.days;
  return (
    <p className={over ? "text-sm font-medium text-destructive" : "text-sm text-muted-foreground"}>
      {b.remaining} of {b.allowed} {b.name.toLowerCase()} days left this session{over ? ". This request goes over the limit." : "."}
    </p>
  );
}

function LeaveTypes() {
  const queryClient = useQueryClient();
  const types = useQuery({ queryKey: ["leave-types"], queryFn: () => api.get<LeaveType[]>("/staff/leave-types/") });
  const save = useMutation({
    mutationFn: ({ id, ...body }: Partial<LeaveType>) =>
      id ? api.patch<LeaveType>(`/staff/leave-types/${id}/`, body) : api.post<LeaveType>("/staff/leave-types/", body),
    onSuccess: () => {
      toast({ title: "Leave type saved" });
      void queryClient.invalidateQueries({ queryKey: ["leave-types"] });
      void queryClient.invalidateQueries({ queryKey: ["leave-balances"] });
    },
  });

  function row(t?: LeaveType) {
    return (
      <form key={t?.id ?? "new"} className="flex flex-wrap items-center gap-2"
        onSubmit={(e) => {
          e.preventDefault();
          const form = e.currentTarget;
          const f = new FormData(form);
          const days = String(f.get("days") ?? "").trim();
          save.mutate(
            { id: t?.id, name: String(f.get("name")), days_per_year: days === "" ? null : Number(days), is_active: t ? f.get("is_active") === "on" : true },
            { onSuccess: () => !t && form.reset() },
          );
        }}>
        <Input name="name" aria-label="Name" required maxLength={60} defaultValue={t?.name} placeholder="New leave type" className="h-9 w-48" />
        <Input name="days" type="number" min={0} max={365} aria-label="Days a year" defaultValue={t?.days_per_year ?? ""} placeholder="No limit" className="h-9 w-28" />
        <span className="text-sm text-muted-foreground">days a year</span>
        {t && (
          <label className="flex items-center gap-2 text-sm">
            <input type="checkbox" name="is_active" defaultChecked={t.is_active} className="h-4 w-4 accent-primary" />
            In use
          </label>
        )}
        <Button type="submit" size="sm" variant="outline" disabled={save.isPending}>{t ? "Save" : "Add"}</Button>
      </form>
    );
  }

  return (
    <Panel title="Leave types">
      <p className="text-sm text-muted-foreground">Set the yearly allowance to match your school's rules. Leave the number empty for no limit.</p>
      <ErrorNote error={types.error ?? save.error} />
      <div className="space-y-2">
        {types.data?.map((t) => row(t))}
        {row()}
      </div>
    </Panel>
  );
}
