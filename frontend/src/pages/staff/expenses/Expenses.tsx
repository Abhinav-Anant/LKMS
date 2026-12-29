import { keepPreviousData, useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";
import { useSearchParams } from "react-router-dom";

import { NativeSelect } from "@/components/Field";
import { ErrorNote, Panel } from "@/components/Panel";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { api, fetchFileUrl } from "@/lib/api";
import { useAuth } from "@/lib/auth";
import { formatDate, formatMoney, todayISO } from "@/lib/labels";
import type { Expense, ExpenseCategory, ExpenseSummary, Paginated } from "@/lib/types";

import { openPdf } from "../fees/receipt";
import { Categories } from "./Categories";
import { ExpenseForm } from "./ExpenseForm";

async function downloadCsv(query: Record<string, string>) {
  const search = new URLSearchParams(Object.entries(query).filter(([, value]) => value));
  const url = await fetchFileUrl(`/expenses/entries/export/?${search}`);
  const link = document.createElement("a");
  link.href = url;
  link.download = "expenses.csv";
  link.click();
  URL.revokeObjectURL(url);
}

export default function Expenses() {
  const { can } = useAuth();
  const [params, setParams] = useSearchParams();
  const [exportError, setExportError] = useState<unknown>(null);
  const today = todayISO();
  const from = params.get("from") ?? `${today.slice(0, 8)}01`;
  const to = params.get("to") ?? today;
  const category = params.get("category") ?? "";
  const search = params.get("search") ?? "";
  const page = Number(params.get("page") ?? "1");
  const set = (key: string, value: string) => {
    const next = new URLSearchParams(params);
    if (value || key === "from" || key === "to") next.set(key, value);
    else next.delete(key);
    if (key !== "page") next.delete("page");
    setParams(next, { replace: true });
  };

  const filters = { spent_on__gte: from, spent_on__lte: to, category, search };
  const categories = useQuery({ queryKey: ["expense-categories"], queryFn: () => api.get<ExpenseCategory[]>("/expenses/categories/") });
  const summary = useQuery({
    queryKey: ["expense-summary", from, to],
    queryFn: () => api.get<ExpenseSummary>("/expenses/summary/", { from, to }),
  });
  const list = useQuery({
    queryKey: ["expenses", filters, page],
    queryFn: () => api.get<Paginated<Expense>>("/expenses/entries/", { ...filters, page }),
    placeholderData: keepPreviousData,
  });

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-bold">Expenses</h1>
      <div className="flex flex-wrap items-end gap-3">
        <label className="space-y-1 text-sm">
          <span className="block font-medium">From</span>
          <Input type="date" value={from} max={today} onChange={(e) => set("from", e.target.value)} className="w-44" />
        </label>
        <label className="space-y-1 text-sm">
          <span className="block font-medium">To</span>
          <Input type="date" value={to} onChange={(e) => set("to", e.target.value)} className="w-44" />
        </label>
      </div>
      <Summary summary={summary.data} error={summary.error} />

      <div className="grid gap-6 lg:grid-cols-3">
        <div className="space-y-3 lg:col-span-2">
          <div className="flex flex-wrap items-end gap-2">
            <NativeSelect aria-label="Category" value={category} onChange={(e) => set("category", e.target.value)} className="w-52">
              <option value="">All categories</option>
              {categories.data?.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
            </NativeSelect>
            <Input type="search" aria-label="Search" placeholder="Paid to, voucher, details" value={search} onChange={(e) => set("search", e.target.value)} className="w-60" />
            <Button variant="outline" onClick={() => { setExportError(null); downloadCsv(filters).catch(setExportError); }}>Download CSV</Button>
          </div>
          <ErrorNote error={list.error ?? exportError} />
          <ul className="space-y-3">
            {list.data?.results.map((e) => <ExpenseCard key={e.id} expense={e} canCancel={can("expenses.cancel")} />)}
            {list.data?.results.length === 0 && <li className="rounded-lg border bg-background p-6 text-center text-muted-foreground">No expenses for these dates.</li>}
          </ul>
          {list.data && (list.data.previous || list.data.next) && (
            <div className="flex items-center justify-between text-sm">
              <span className="text-muted-foreground">{list.data.count} entries</span>
              <div className="flex gap-2">
                <Button variant="outline" size="sm" disabled={!list.data.previous} onClick={() => set("page", String(page - 1))}>Previous</Button>
                <Button variant="outline" size="sm" disabled={!list.data.next} onClick={() => set("page", String(page + 1))}>Next</Button>
              </div>
            </div>
          )}
        </div>
        {can("expenses.record") && (
          <div className="space-y-4">
            <ExpenseForm categories={categories.data ?? []} />
            <Categories categories={categories.data ?? []} />
          </div>
        )}
      </div>
    </div>
  );
}

function Summary({ summary, error }: { summary?: ExpenseSummary; error: unknown }) {
  return (
    <Panel title="Money in and out">
      <ErrorNote error={error} />
      {summary && (
        <>
          <dl className="flex flex-wrap gap-8">
            {[
              ["Fees received", summary.fees_received],
              ["Spent", summary.spent],
              ["Difference", summary.difference],
            ].map(([label, value]) => (
              <div key={label}>
                <dt className="text-sm text-muted-foreground">{label}</dt>
                <dd className="text-xl font-semibold tabular-nums">{formatMoney(value)}</dd>
              </div>
            ))}
          </dl>
          {summary.by_category.length > 0 && (
            <div className="grid gap-4 text-sm sm:grid-cols-2">
              <Totals title="Spent by category" rows={summary.by_category} />
              <Totals title="Spent by mode" rows={summary.by_mode} />
            </div>
          )}
        </>
      )}
    </Panel>
  );
}

function Totals({ title, rows }: { title: string; rows: { label: string; total: string }[] }) {
  return (
    <div>
      <h3 className="font-medium">{title}</h3>
      <ul>
        {rows.map((r) => (
          <li key={r.label} className="flex justify-between gap-4 border-b py-1">
            <span>{r.label}</span>
            <span className="tabular-nums">{formatMoney(r.total)}</span>
          </li>
        ))}
      </ul>
    </div>
  );
}

function ExpenseCard({ expense: e, canCancel }: { expense: Expense; canCancel: boolean }) {
  const queryClient = useQueryClient();
  const [cancelling, setCancelling] = useState(false);
  const [reason, setReason] = useState("");
  const [billError, setBillError] = useState<unknown>(null);
  const cancel = useMutation({
    mutationFn: () => api.post(`/expenses/entries/${e.id}/cancel/`, { reason }),
    onSuccess: () => {
      setCancelling(false);
      void queryClient.invalidateQueries({ queryKey: ["expenses"] });
      void queryClient.invalidateQueries({ queryKey: ["expense-summary"] });
    },
  });
  const cancelled = e.status === "cancelled";

  return (
    <li className="space-y-2 rounded-lg border bg-background p-4 text-sm">
      <div className="flex flex-wrap items-baseline justify-between gap-2">
        <p className="font-medium">
          {e.paid_to} <span className="font-normal text-muted-foreground">· {e.category_name} · {formatDate(e.spent_on)}</span>
        </p>
        <p className={cancelled ? "text-base tabular-nums text-muted-foreground line-through" : "text-base font-semibold tabular-nums"}>{formatMoney(e.amount)}</p>
      </div>
      <p>{e.description}</p>
      <p className="text-muted-foreground">
        <span className="font-mono">{e.voucher_number}</span> · {e.mode_label}
        {e.reference && ` · ${e.reference}`}
        {e.recorded_by && ` · entered by ${e.recorded_by}`}
      </p>
      {cancelled && <p className="text-destructive">Cancelled{e.cancelled_by && ` by ${e.cancelled_by}`}: {e.cancel_reason}</p>}
      <ErrorNote error={billError ?? cancel.error} />
      <div className="flex flex-wrap gap-2">
        {e.has_bill && <Button variant="outline" size="sm" onClick={() => openPdf(`/expenses/entries/${e.id}/bill/`).catch(setBillError)}>View bill</Button>}
        {canCancel && !cancelled && !cancelling && <Button variant="ghost" size="sm" onClick={() => setCancelling(true)}>Cancel entry</Button>}
      </div>
      {cancelling && (
        <form className="flex flex-wrap items-end gap-2" onSubmit={(ev) => { ev.preventDefault(); cancel.mutate(); }}>
          <Input className="h-9 max-w-xs" value={reason} onChange={(ev) => setReason(ev.target.value)} placeholder="Why is it wrong?" aria-label="Reason" required />
          <Button type="submit" size="sm" variant="destructive" disabled={!reason || cancel.isPending}>Cancel entry</Button>
          <Button type="button" size="sm" variant="ghost" onClick={() => setCancelling(false)}>Back</Button>
        </form>
      )}
    </li>
  );
}
