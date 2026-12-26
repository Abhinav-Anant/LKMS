import { useMutation, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";

import { ErrorNote, Panel } from "@/components/Panel";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { api } from "@/lib/api";
import type { ExpenseCategory } from "@/lib/types";

export function Categories({ categories }: { categories: ExpenseCategory[] }) {
  const queryClient = useQueryClient();
  const [name, setName] = useState("");
  const done = () => void queryClient.invalidateQueries({ queryKey: ["expense-categories"] });
  const add = useMutation({
    mutationFn: () => api.post("/expenses/categories/", { name }),
    onSuccess: () => { setName(""); done(); },
  });
  const toggle = useMutation({
    mutationFn: (c: ExpenseCategory) => api.patch(`/expenses/categories/${c.id}/`, { is_active: !c.is_active }),
    onSuccess: done,
  });

  return (
    <Panel title="Categories">
      <ul className="text-sm">
        {categories.map((c) => (
          <li key={c.id} className="flex items-center justify-between gap-2 border-b py-1">
            <span className={c.is_active ? "" : "text-muted-foreground line-through"}>{c.name}</span>
            <Button variant="ghost" size="sm" onClick={() => toggle.mutate(c)} disabled={toggle.isPending} aria-label={`${c.is_active ? "Retire" : "Use again"} ${c.name}`}>
              {c.is_active ? "Retire" : "Use again"}
            </Button>
          </li>
        ))}
      </ul>
      <ErrorNote error={add.error ?? toggle.error} />
      <form className="flex gap-2" onSubmit={(e) => { e.preventDefault(); add.mutate(); }}>
        <Input value={name} onChange={(e) => setName(e.target.value)} maxLength={60} placeholder="New category" aria-label="New category" required />
        <Button type="submit" variant="outline" disabled={!name.trim() || add.isPending}>Add</Button>
      </form>
    </Panel>
  );
}
