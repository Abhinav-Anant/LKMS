import { useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { Link } from "react-router-dom";

import { ErrorNote, Panel } from "@/components/Panel";
import { Input } from "@/components/ui/input";
import { api } from "@/lib/api";
import { formatDate, todayISO } from "@/lib/labels";
import type { HomeworkOverview as Overview } from "@/lib/types";

export default function HomeworkOverview() {
  const [from, setFrom] = useState("");
  const [to, setTo] = useState("");
  const data = useQuery({
    queryKey: ["homework-overview", from, to],
    queryFn: () => api.get<Overview>("/homework/overview/", { from, to }),
  });
  const d = data.data;
  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h1 className="text-2xl font-bold">Homework</h1>
        <div className="flex flex-wrap gap-2">
          <label className="flex items-center gap-2 text-sm">
            From <Input type="date" value={from || d?.from || ""} max={todayISO()} onChange={(e) => setFrom(e.target.value)} />
          </label>
          <label className="flex items-center gap-2 text-sm">
            To <Input type="date" value={to || d?.to || ""} max={todayISO()} onChange={(e) => setTo(e.target.value)} />
          </label>
        </div>
      </div>
      <ErrorNote error={data.error} />
      {d && (
        <>
          <Panel title="Posted by class">
            <ul className="divide-y">
              {d.sections.map((s) => (
                <li key={s.id} className="flex flex-wrap justify-between gap-2 py-2 text-sm">
                  <Link to={`/staff/classes/${s.id}/homework`} className="font-medium text-primary underline-offset-4 hover:underline">
                    {s.label}
                  </Link>
                  <span className={s.posts ? "" : "text-destructive"}>
                    {s.posts ? `${s.posts} posts · last on ${formatDate(s.last_posted!)}` : "Nothing posted"}
                  </span>
                </li>
              ))}
            </ul>
          </Panel>
          <Panel title="Children who missed homework">
            {d.students.length === 0 && <p className="text-sm text-muted-foreground">Nobody has been marked incomplete or not done.</p>}
            <ul className="divide-y">
              {d.students.map((s) => (
                <li key={s.student} className="flex flex-wrap justify-between gap-2 py-2 text-sm">
                  <span className="font-medium">{s.name} · {s.class_label}</span>
                  <span>{s.not_done} not done · {s.incomplete} incomplete · out of {s.marked} checked</span>
                </li>
              ))}
            </ul>
          </Panel>
        </>
      )}
    </div>
  );
}
