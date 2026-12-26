import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";

import { ErrorNote } from "@/components/Panel";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { toast } from "@/hooks/use-toast";
import { api } from "@/lib/api";
import { formatDate } from "@/lib/labels";
import type { Paginated, StaffLeaveRequest } from "@/lib/types";

export default function StudentLeave() {
  const [status, setStatus] = useState("pending");
  const [page, setPage] = useState(1);
  const queryClient = useQueryClient();
  const list = useQuery({
    queryKey: ["student-leave", status, page],
    queryFn: () => api.get<Paginated<StaffLeaveRequest>>("/attendance/leave/", { status, page }),
  });
  const [notes, setNotes] = useState<Record<number, string>>({});
  const decide = useMutation({
    mutationFn: ({ id, decision }: { id: number; decision: "approved" | "rejected" }) =>
      api.post<StaffLeaveRequest>(`/attendance/leave/${id}/decide/`, { decision, note: notes[id] ?? "" }),
    onSuccess: (data) => {
      void queryClient.invalidateQueries({ queryKey: ["student-leave"] });
      void queryClient.invalidateQueries({ queryKey: ["attendance"] });
      toast({ title: `${data.status_label}: ${data.student_name}` });
    },
  });

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-bold">Student leave requests</h1>
      <div className="flex flex-wrap gap-2" role="tablist" aria-label="Status">
        {[["pending", "Waiting"], ["approved", "Approved"], ["rejected", "Not approved"], ["", "All"]].map(([value, label]) => (
          <Button key={value} role="tab" aria-selected={status === value} size="sm" variant={status === value ? "default" : "outline"}
            onClick={() => { setStatus(value); setPage(1); }}>
            {label}
          </Button>
        ))}
      </div>
      <ErrorNote error={list.error ?? decide.error} />
      <ul className="space-y-3">
        {list.data?.results.map((r) => (
          <li key={r.id} className="space-y-2 rounded-lg border bg-background p-4">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <h2 className="font-semibold">{r.student_name} <span className="font-normal text-muted-foreground">{r.class_label}</span></h2>
              <Badge variant="outline">{r.status_label}</Badge>
            </div>
            <p className="text-sm">
              {formatDate(r.start_date)}{r.end_date !== r.start_date && ` to ${formatDate(r.end_date)}`} · {r.reason}
            </p>
            {r.decided_by_name && <p className="text-xs text-muted-foreground">By {r.decided_by_name}. {r.decision_note}</p>}
            {r.can_decide && (
              <div className="flex flex-wrap items-center gap-2">
                <Input aria-label={`Note to the parent of ${r.student_name}`} placeholder="Note to the parent (optional)" maxLength={200}
                  className="max-w-sm" value={notes[r.id] ?? ""} onChange={(e) => setNotes((n) => ({ ...n, [r.id]: e.target.value }))} />
                <Button size="sm" disabled={decide.isPending} onClick={() => decide.mutate({ id: r.id, decision: "approved" })}>Approve</Button>
                <Button size="sm" variant="outline" disabled={decide.isPending} onClick={() => decide.mutate({ id: r.id, decision: "rejected" })}>
                  Do not approve
                </Button>
              </div>
            )}
          </li>
        ))}
        {list.data?.results.length === 0 && <li className="rounded-lg border bg-background p-6 text-center text-muted-foreground">No requests here.</li>}
      </ul>
      {list.data && (list.data.next || list.data.previous) && (
        <div className="flex gap-2">
          <Button size="sm" variant="outline" disabled={!list.data.previous} onClick={() => setPage(page - 1)}>Previous</Button>
          <Button size="sm" variant="outline" disabled={!list.data.next} onClick={() => setPage(page + 1)}>Next</Button>
        </div>
      )}
    </div>
  );
}
