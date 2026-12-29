import { useMutation, useQueryClient } from "@tanstack/react-query";
import { useRef, useState } from "react";

import { Field, NativeSelect } from "@/components/Field";
import { ErrorNote, Panel } from "@/components/Panel";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { ApiError, api } from "@/lib/api";
import { todayISO } from "@/lib/labels";
import type { Expense, ExpenseCategory } from "@/lib/types";

const MODES = [
  ["cash", "Cash"],
  ["upi", "UPI"],
  ["bank_transfer", "Bank transfer"],
  ["cheque", "Cheque"],
];

export function ExpenseForm({ categories }: { categories: ExpenseCategory[] }) {
  const queryClient = useQueryClient();
  const empty = () => ({ spent_on: todayISO(), category: "", amount: "", mode: "cash", paid_to: "", description: "", reference: "" });
  const [form, setForm] = useState(empty);
  const [bill, setBill] = useState<File | null>(null);
  const [saved, setSaved] = useState("");
  const fileInput = useRef<HTMLInputElement>(null);
  const change = (key: keyof ReturnType<typeof empty>) => (e: { target: { value: string } }) => setForm({ ...form, [key]: e.target.value });
  const needsReference = form.mode === "cheque" || form.mode === "bank_transfer";

  const save = useMutation({
    mutationFn: () => {
      const body = new FormData();
      for (const [key, value] of Object.entries(form)) body.append(key, value);
      if (bill) body.append("bill", bill);
      return api.post<Expense>("/expenses/entries/", body);
    },
    onMutate: () => setSaved(""),
    onSuccess: (expense) => {
      setForm(empty());
      setBill(null);
      if (fileInput.current) fileInput.current.value = "";
      setSaved(expense.voucher_number);
      void queryClient.invalidateQueries({ queryKey: ["expenses"] });
      void queryClient.invalidateQueries({ queryKey: ["expense-summary"] });
    },
  });
  const errors = save.error instanceof ApiError ? save.error.fieldErrors : {};

  return (
    <Panel title="Add an expense">
      <form className="space-y-3" onSubmit={(e) => { e.preventDefault(); save.mutate(); }}>
        <div className="grid grid-cols-2 gap-2">
          <Field label="Date" required error={errors.spent_on}>
            <Input type="date" value={form.spent_on} max={todayISO()} onChange={change("spent_on")} />
          </Field>
          <Field label="Amount (₹)" required error={errors.amount}>
            <Input inputMode="decimal" value={form.amount} onChange={change("amount")} />
          </Field>
        </div>
        <Field label="Category" required error={errors.category}>
          <NativeSelect value={form.category} onChange={change("category")}>
            <option value="">Choose</option>
            {categories.filter((c) => c.is_active).map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
          </NativeSelect>
        </Field>
        <Field label="Paid to" required error={errors.paid_to}>
          <Input value={form.paid_to} onChange={change("paid_to")} maxLength={100} />
        </Field>
        <Field label="What for" required error={errors.description}>
          <Input value={form.description} onChange={change("description")} maxLength={200} />
        </Field>
        <Field label="Paid by" required error={errors.mode}>
          <NativeSelect value={form.mode} onChange={change("mode")}>
            {MODES.map(([value, label]) => <option key={value} value={value}>{label}</option>)}
          </NativeSelect>
        </Field>
        <Field label="Cheque or transaction number" required={needsReference} error={errors.reference}>
          <Input value={form.reference} onChange={change("reference")} maxLength={100} />
        </Field>
        <Field label="Bill" hint="Photo or PDF" error={errors.bill}>
          <Input ref={fileInput} type="file" accept="image/jpeg,image/png,application/pdf" onChange={(e) => setBill(e.target.files?.[0] ?? null)} />
        </Field>
        {save.error && !Object.keys(errors).length && <ErrorNote error={save.error} />}
        {saved && <p role="status" className="text-sm text-emerald-700">Saved as {saved}.</p>}
        <Button type="submit" disabled={save.isPending}>Save expense</Button>
      </form>
    </Panel>
  );
}
