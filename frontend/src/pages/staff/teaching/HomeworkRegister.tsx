import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState, type FormEvent } from "react";

import { NativeSelect } from "@/components/Field";
import { ErrorNote } from "@/components/Panel";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { toast } from "@/hooks/use-toast";
import { api } from "@/lib/api";
import { formatDate, HOMEWORK_STATUS } from "@/lib/labels";
import type { HomeworkPost, HomeworkRegisterRow, HomeworkStatus } from "@/lib/types";

const QUICK_COMMENTS = ["Good work", "Please complete it", "Notebook not brought", "Please revise at home", "Write more neatly"];

interface Register {
  students: HomeworkRegisterRow[];
}

type Edit = { status?: HomeworkStatus; comment?: string };

/** Mark who did a post's homework, comment on a child and answer parents. */
export function HomeworkRegister({ post }: { post: HomeworkPost }) {
  const queryClient = useQueryClient();
  const key = ["homework-register", post.id];
  const data = useQuery({ queryKey: key, queryFn: () => api.get<Register>(`/homework/${post.id}/register/`) });
  const [edits, setEdits] = useState<Record<number, Edit>>({});
  const refresh = (register: Register) => {
    queryClient.setQueryData(key, register);
    void queryClient.invalidateQueries({ queryKey: ["homework"] });
    void queryClient.invalidateQueries({ queryKey: ["homework-questions"] });
  };
  const save = useMutation({
    mutationFn: () =>
      api.put<Register>(`/homework/${post.id}/register/`, {
        students: Object.entries(edits).map(([student, edit]) => ({ student: Number(student), ...edit })),
      }),
    onSuccess: (register) => {
      setEdits({});
      refresh(register);
      toast({ title: "Saved" });
    },
  });
  const reply = useMutation({
    mutationFn: (body: { student: number; text: string }) => api.post<Register>(`/homework/${post.id}/reply/`, body),
    onSuccess: refresh,
  });

  const rows = data.data?.students ?? [];
  const isHomework = post.kind === "homework";
  const set = (student: number, edit: Edit) => setEdits((all) => ({ ...all, [student]: { ...all[student], ...edit } }));
  const markAll = () => rows.filter((r) => !(edits[r.student]?.status ?? r.status)).forEach((r) => set(r.student, { status: "done" }));

  function send(e: FormEvent<HTMLFormElement>, student: number) {
    e.preventDefault();
    const form = e.currentTarget;
    const text = String(new FormData(form).get("text") ?? "").trim();
    if (text) reply.mutate({ student, text }, { onSuccess: () => form.reset() });
  }

  return (
    <div className="space-y-3 border-t pt-3">
      <ErrorNote error={data.error} />
      <datalist id="homework-comments">{QUICK_COMMENTS.map((c) => <option key={c} value={c} />)}</datalist>
      {isHomework && rows.length > 0 && (
        <Button type="button" variant="outline" size="sm" onClick={markAll}>Mark everyone else done</Button>
      )}
      <ul className="divide-y">
        {rows.map((row) => (
          <li key={row.student} className="space-y-2 py-2">
            <div className="flex flex-wrap items-center gap-2">
              <span className="min-w-40 flex-1 text-sm font-medium">
                {row.roll_number ? `${row.roll_number}. ` : ""}{row.name}
                <span className="ml-2 text-xs font-normal text-muted-foreground">
                  {row.seen_at ? `Seen ${formatDate(row.seen_at)}` : "Not seen"}
                </span>
                {row.awaiting_reply && <Badge className="ml-2">Question</Badge>}
              </span>
              {isHomework && (
                <NativeSelect aria-label={`Homework status of ${row.name}`} className="w-40"
                  value={edits[row.student]?.status ?? row.status}
                  onChange={(e) => set(row.student, { status: e.target.value as HomeworkStatus })}>
                  <option value="">Not marked</option>
                  {Object.entries(HOMEWORK_STATUS).map(([value, s]) => <option key={value} value={value}>{s.label}</option>)}
                </NativeSelect>
              )}
              <Input aria-label={`Comment for ${row.name}`} placeholder="Comment" list="homework-comments" maxLength={500}
                className="w-full sm:w-72" value={edits[row.student]?.comment ?? row.comment}
                onChange={(e) => set(row.student, { comment: e.target.value })} />
            </div>
            {row.messages.length > 0 && (
              <div className="space-y-1 pl-4">
                {row.messages.map((m) => (
                  <p key={m.id} className="rounded-md bg-muted p-2 text-sm">
                    <span className="font-medium">{m.from_parent ? "Parent" : "School"}:</span> {m.text}
                  </p>
                ))}
                <form onSubmit={(e) => send(e, row.student)} className="flex gap-2">
                  <Input name="text" aria-label={`Reply to ${row.name}'s parents`} placeholder="Reply" maxLength={500} />
                  <Button type="submit" size="sm" disabled={reply.isPending}>Reply</Button>
                </form>
              </div>
            )}
          </li>
        ))}
      </ul>
      <ErrorNote error={save.error ?? reply.error} />
      {rows.length > 0 && (
        <Button type="button" disabled={save.isPending || Object.keys(edits).length === 0} onClick={() => save.mutate()}>
          {save.isPending ? "Saving…" : "Save"}
        </Button>
      )}
    </div>
  );
}
