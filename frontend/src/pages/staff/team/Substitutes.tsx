import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";

import { NativeSelect } from "@/components/Field";
import { ErrorNote, Panel } from "@/components/Panel";
import { Input } from "@/components/ui/input";
import { api } from "@/lib/api";
import { todayISO } from "@/lib/labels";

import { STATUS_LABELS, type Board, type CoverRow } from "./api";

export function Substitutes() {
  const queryClient = useQueryClient();
  const [date, setDate] = useState(todayISO());
  const board = useQuery({ queryKey: ["substitutes", date], queryFn: () => api.get<Board>("/staff/substitutes/", { date }) });
  const assign = useMutation({
    mutationFn: (body: { section: number; period: number; substitute: number | null }) =>
      api.post<Board>("/staff/substitutes/", { date, ...body }),
    onSuccess: (data) => {
      queryClient.setQueryData(["substitutes", date], data);
      void queryClient.invalidateQueries({ queryKey: ["my-covers"] });
    },
    onError: () => void board.refetch(),
  });
  const rows: CoverRow[] = board.data?.rows ?? [];
  const open = rows.filter((r) => !r.substitute).length;

  return (
    <Panel title="Substitute teachers" actions={
      <Input type="date" aria-label="Date" value={date} onChange={(e) => e.target.value && setDate(e.target.value)} className="w-44" />
    }>
      <ErrorNote error={board.error ?? assign.error} />
      {board.data && rows.length === 0 && (
        <p className="text-sm text-muted-foreground">
          {board.data.working_day
            ? "No periods need cover. A teacher shows here once marked absent in the register or given approved leave."
            : "There are no classes on this date."}
        </p>
      )}
      {rows.length > 0 && <p className="text-sm text-muted-foreground">{open} of {rows.length} periods still need a teacher.</p>}
      <ul className="divide-y">
        {rows.map((r) => (
          <li key={`${r.section}-${r.period}`} className="flex flex-wrap items-center justify-between gap-2 py-3">
            <div>
              <span className="font-medium">Period {r.period_number} · {r.section_label}</span> · {r.subject}
              <span className="block text-sm text-muted-foreground">{r.absent_name}: {STATUS_LABELS[r.absent_status].toLowerCase()}</span>
            </div>
            <NativeSelect aria-label={`Substitute for period ${r.period_number}, ${r.section_label}`} className="h-9 w-56"
              value={r.substitute ?? ""} disabled={assign.isPending}
              onChange={(e) => assign.mutate({ section: r.section, period: r.period, substitute: e.target.value ? Number(e.target.value) : null })}>
              <option value="">{r.free.length ? "Choose a free teacher" : "Nobody is free"}</option>
              {r.free.map((f) => <option key={f.id} value={f.id}>{f.name}</option>)}
            </NativeSelect>
          </li>
        ))}
      </ul>
    </Panel>
  );
}
