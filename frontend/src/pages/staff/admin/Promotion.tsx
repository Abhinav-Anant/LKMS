import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";

import { NativeSelect } from "@/components/Field";
import { ErrorNote, Panel } from "@/components/Panel";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { toast } from "@/hooks/use-toast";
import { sectionLabel, useSections, useSessions } from "@/lib/academics";
import { api } from "@/lib/api";
import type { PromotionOverview, PromotionStudent, PromotionTarget } from "@/lib/types";

type Decision = "promote" | "detain" | "pass_out" | "later";
interface Choice {
  decision?: Decision;
  section?: number;
}

const targetLabel = (t: PromotionTarget) => `${t.label} (${t.strength} of ${t.capacity})`;

export default function Promotion() {
  const queryClient = useQueryClient();
  const sessions = useSessions();
  const [fromId, setFromId] = useState<number>();
  const [toId, setToId] = useState<number>();
  const [sectionId, setSectionId] = useState<number>();
  const [choices, setChoices] = useState<Record<number, Choice>>({});
  const [rollNumbers, setRollNumbers] = useState(true);

  // Newest first from the API; put them in date order to find "the one after".
  const ordered = [...(sessions.data ?? [])].sort((a, b) => a.start_date.localeCompare(b.start_date));
  const current = ordered.findIndex((s) => s.is_current);
  // Usually from the current session to the next; when the new one is already current, from the one before it.
  const fallback = current >= 0 && !ordered[current + 1] && current > 0 ? ordered[current - 1] : ordered[current];
  const from = ordered.find((s) => s.id === fromId) ?? fallback;
  const later = from ? ordered.filter((s) => s.start_date > from.start_date) : [];
  const to = later.find((s) => s.id === toId) ?? later[0];

  const { sections } = useSections(from?.id);
  const section = sections.data?.find((s) => s.id === sectionId) ?? sections.data?.[0];

  const overview = useQuery({
    queryKey: ["promotion", section?.id, to?.id],
    queryFn: () => api.get<PromotionOverview>("/academics/promotion/", { section: section?.id, to_session: to?.id }),
    enabled: Boolean(section && to),
  });
  const data = overview.data;

  function refresh() {
    setChoices({});
    for (const key of ["promotion", "sections", "my-sections", "students", "student"]) {
      void queryClient.invalidateQueries({ queryKey: [key] });
    }
  }

  const save = useMutation({
    mutationFn: (rows: { student: number; decision: Decision; section: number | null }[]) =>
      api.post<Record<"promote" | "detain" | "pass_out", number>>("/academics/promotion/", {
        section: section?.id, to_session: to?.id, assign_roll_numbers: rollNumbers, rows,
      }),
    onSuccess: (r) => {
      refresh();
      toast({ title: "Saved", description: `${r.promote} promoted, ${r.detain} kept in the same class, ${r.pass_out} passed out.` });
    },
  });
  const undo = useMutation({
    mutationFn: (student: number) => api.post("/academics/promotion/undo/", { section: section?.id, to_session: to?.id, student }),
    onSuccess: () => {
      refresh();
      toast({ title: "Undone" });
    },
  });
  const copy = useMutation({
    mutationFn: () => api.post<{ created: number }>("/academics/promotion/copy-sections/", { from_session: from?.id, to_session: to?.id }),
    onSuccess: (r) => {
      refresh();
      toast({ title: r.created ? `${r.created} sections added to ${to?.name}` : `${to?.name} already has all these sections` });
    },
  });
  const busy = save.isPending || undo.isPending || copy.isPending;

  const usual: Decision = data?.next_class ? "promote" : data?.pass_out_problem ? "later" : "pass_out";

  function targets(decision: Decision): PromotionTarget[] {
    if (decision === "promote") return data?.promote_sections ?? [];
    return decision === "detain" ? (data?.detain_sections ?? []) : [];
  }

  /** What will happen to a student: what was picked, else the usual move into the section of the same name. */
  function resolve(student: PromotionStudent): { decision: Decision; section?: number } {
    const choice = choices[student.student] ?? {};
    const decision = choice.decision ?? usual;
    const options = targets(decision);
    const target = options.find((t) => t.id === choice.section) ?? options.find((t) => t.name === section?.name) ?? options[0];
    return { decision, section: target?.id };
  }

  const waiting = data?.students.filter((s) => s.can_move) ?? [];
  const rows = waiting
    .map((s) => ({ student: s.student, ...resolve(s) }))
    .filter((r) => r.decision !== "later")
    .map((r) => ({ ...r, section: r.section ?? null }));
  const missingSection = rows.some((r) => r.decision !== "pass_out" && !r.section);

  function reset() {
    setChoices({});
    save.reset();
    undo.reset();
  }

  function submit() {
    const count = (d: Decision) => rows.filter((r) => r.decision === d).length;
    const parts = [
      count("promote") && `${count("promote")} promoted to ${data?.next_class}`,
      count("detain") && `${count("detain")} kept in the same class`,
      count("pass_out") && `${count("pass_out")} passed out of the school (their parents' portal access ends)`,
    ].filter(Boolean);
    if (window.confirm(`${data?.section_label}: ${parts.join(", ")}. Save?`)) save.mutate(rows);
  }

  return (
    <Panel title="Year-end promotion">
      <p className="text-sm text-muted-foreground">
        Move each section into the next session. You can do this before the session ends: registers, marks and fees of the
        old session keep working. Children who are leaving need a TC instead, so choose Decide later for them.
      </p>
      <div className="flex flex-wrap gap-3">
        <label className="block space-y-1 text-sm sm:w-48">
          <span className="font-medium">From session</span>
          <NativeSelect value={from?.id ?? ""} disabled={busy} onChange={(e) => { setFromId(Number(e.target.value)); setToId(undefined); setSectionId(undefined); reset(); }}>
            {ordered.map((s) => <option key={s.id} value={s.id}>{s.name}{s.is_current ? " (current)" : ""}</option>)}
          </NativeSelect>
        </label>
        <label className="block space-y-1 text-sm sm:w-48">
          <span className="font-medium">To session</span>
          <NativeSelect value={to?.id ?? ""} disabled={busy || !later.length} onChange={(e) => { setToId(Number(e.target.value)); reset(); }}>
            {later.map((s) => <option key={s.id} value={s.id}>{s.name}</option>)}
          </NativeSelect>
        </label>
        <label className="block space-y-1 text-sm sm:w-48">
          <span className="font-medium">Section</span>
          <NativeSelect value={section?.id ?? ""} disabled={busy} onChange={(e) => { setSectionId(Number(e.target.value)); reset(); }}>
            {sections.data?.map((s) => <option key={s.id} value={s.id}>{sectionLabel(s)}</option>)}
          </NativeSelect>
        </label>
      </div>

      {sessions.data && !to && (
        <p className="text-sm">There is no later session yet. Add it in the Sessions tab first.</p>
      )}
      <ErrorNote error={sessions.error ?? sections.error ?? overview.error ?? save.error ?? undo.error ?? copy.error} />

      {to && (
        <div className="flex flex-wrap items-center gap-3">
          <Button variant="outline" size="sm" disabled={busy} onClick={() => copy.mutate()}>
            Copy sections from {from?.name} to {to.name}
          </Button>
          <span className="text-sm text-muted-foreground">Adds any missing sections. Class teachers are not copied.</span>
        </div>
      )}

      {data && data.next_class && data.promote_sections.length === 0 && (
        <p className="text-sm text-destructive">{to?.name} has no section of {data.next_class} yet. Copy the sections or add one first.</p>
      )}
      {data && !data.next_class && data.pass_out_problem && <p className="text-sm">{data.pass_out_problem}</p>}
      {data && data.students.length === 0 && <p className="text-sm text-muted-foreground">No students in this section.</p>}

      {data && data.students.length > 0 && (
        <>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead className="text-left text-muted-foreground">
                <tr>
                  <th className="p-2">Roll</th>
                  <th className="p-2">Student</th>
                  <th className="p-2">{data.result_term ? `${data.result_term} result` : "Result"}</th>
                  <th className="p-2">Decision</th>
                  <th className="p-2">New section</th>
                </tr>
              </thead>
              <tbody>
                {data.students.map((s) => {
                  const row = resolve(s);
                  const options = targets(row.decision);
                  return (
                    <tr key={s.student} className="border-t">
                      <td className="p-2">{s.roll_number ?? "–"}</td>
                      <td className="p-2">
                        <span className="font-medium">{s.name}</span>{" "}
                        <span className="text-muted-foreground">{s.admission_number}</span>
                      </td>
                      <td className="p-2">{s.percent ? `${s.percent}% ${s.result}` : "–"}</td>
                      {s.can_move ? (
                        <>
                          <td className="p-2">
                            <NativeSelect className="h-9 w-56" aria-label={`Decision for ${s.name}`} value={row.decision} disabled={busy}
                              onChange={(e) => setChoices((c) => ({ ...c, [s.student]: { decision: e.target.value as Decision } }))}>
                              {data.next_class && <option value="promote">Promote</option>}
                              <option value="detain">Keep in same class</option>
                              {!data.next_class && !data.pass_out_problem && <option value="pass_out">Pass out</option>}
                              <option value="later">Decide later</option>
                            </NativeSelect>
                          </td>
                          <td className="p-2">
                            {options.length > 0 ? (
                              <NativeSelect className="h-9 w-56" aria-label={`New section for ${s.name}`} value={row.section ?? ""} disabled={busy}
                                onChange={(e) => setChoices((c) => ({ ...c, [s.student]: { decision: row.decision, section: Number(e.target.value) } }))}>
                                {options.map((t) => <option key={t.id} value={t.id}>{targetLabel(t)}</option>)}
                              </NativeSelect>
                            ) : row.decision === "promote" || row.decision === "detain" ? "No section yet" : "–"}
                          </td>
                        </>
                      ) : (
                        <>
                          <td className="p-2"><Badge variant="secondary">{s.status_label}</Badge></td>
                          <td className="p-2">
                            <span className="flex flex-wrap items-center gap-2">
                              {s.new_section || "–"}{s.new_roll_number ? ` · Roll ${s.new_roll_number}` : ""}
                              {s.status !== "active" && (
                                <Button variant="ghost" size="sm" disabled={busy} aria-label={`Undo for ${s.name}`} onClick={() => undo.mutate(s.student)}>
                                  Undo
                                </Button>
                              )}
                            </span>
                          </td>
                        </>
                      )}
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
          {waiting.length > 0 && (
            <div className="flex flex-wrap items-center gap-4 border-t pt-3">
              <label className="flex items-center gap-2 text-sm">
                <input type="checkbox" className="h-4 w-4" checked={rollNumbers} disabled={busy} onChange={(e) => setRollNumbers(e.target.checked)} />
                Give new roll numbers in name order
              </label>
              <Button disabled={busy || rows.length === 0 || missingSection} onClick={submit}>
                Save for {rows.length} {rows.length === 1 ? "student" : "students"}
              </Button>
            </div>
          )}
        </>
      )}
    </Panel>
  );
}
