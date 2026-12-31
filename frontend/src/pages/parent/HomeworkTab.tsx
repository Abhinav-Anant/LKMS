import { useInfiniteQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { useEffect, useRef, useState, type FormEvent } from "react";
import { useSearchParams } from "react-router-dom";

import { NativeSelect } from "@/components/Field";
import { HomeworkItem } from "@/components/HomeworkItem";
import { ErrorNote } from "@/components/Panel";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { toast } from "@/hooks/use-toast";
import { api } from "@/lib/api";
import { formatDate, HOMEWORK_STATUS, todayISO } from "@/lib/labels";
import type { ChildHomework, ChildHomeworkPage } from "@/lib/types";
import { cn } from "@/lib/utils";

export function HomeworkTab({ id }: { id: string }) {
  const [params, setParams] = useSearchParams();
  const only = params.get("post") ?? "";
  const [month, setMonth] = useState("");
  const [subject, setSubject] = useState("");
  const [search, setSearch] = useState("");
  const key = ["parent-homework", id, only, month, subject, search];
  const data = useInfiniteQuery({
    queryKey: key,
    queryFn: ({ pageParam }) =>
      api.get<ChildHomeworkPage>(`/parent/children/${id}/homework/`, { post: only, month, subject, search, page: pageParam }),
    initialPageParam: 1,
    getNextPageParam: (last, pages) => (last.has_more ? pages.length + 1 : undefined),
    refetchOnMount: "always",
    placeholderData: (previous) => previous,
  });
  const posts = data.data?.pages.flatMap((p) => p.results) ?? [];
  const first = data.data?.pages[0];
  const summary = first?.summary;
  const marked = summary ? summary.done + summary.incomplete + summary.not_done : 0;

  // Tell the school which posts have been shown to a parent.
  const seen = useRef(new Set<string>());
  const unseen = posts.filter((p) => !seen.current.has(`${id}-${p.id}`)).map((p) => p.id).slice(0, 20);
  const unseenKey = unseen.join(",");
  useEffect(() => {
    if (!unseenKey) return;
    const ids = unseenKey.split(",").map(Number);
    ids.forEach((post) => seen.current.add(`${id}-${post}`));
    api.post(`/parent/children/${id}/homework/seen/`, { ids }).catch(() => ids.forEach((post) => seen.current.delete(`${id}-${post}`)));
  }, [id, unseenKey]);

  return (
    <div className="space-y-3">
      {only ? (
        <Button variant="outline" size="sm" onClick={() => setParams({ tab: "homework" }, { replace: true })}>
          Show all homework
        </Button>
      ) : (
        <>
          {summary && marked > 0 && (
            <p className="rounded-lg border bg-background p-4 text-sm">
              <span className="font-semibold">
                {new Date(`${summary.month}-01T00:00:00`).toLocaleDateString("en-IN", { month: "long", year: "numeric" })}:
              </span>{" "}
              {summary.done} of {marked} done
              {summary.incomplete > 0 && ` · ${summary.incomplete} incomplete`}
              {summary.not_done > 0 && ` · ${summary.not_done} not done`}
            </p>
          )}
          <div className="grid gap-2 sm:grid-cols-3">
            <Input type="month" aria-label="Month" value={month} max={todayISO().slice(0, 7)} onChange={(e) => setMonth(e.target.value)} />
            <NativeSelect aria-label="Subject" value={subject} onChange={(e) => setSubject(e.target.value)}>
              <option value="">All subjects</option>
              {first?.subjects.map((s) => <option key={s.id} value={s.id}>{s.name}</option>)}
            </NativeSelect>
            <Input type="search" aria-label="Search homework" placeholder="Search homework" value={search}
              onChange={(e) => setSearch(e.target.value)} />
          </div>
        </>
      )}
      <ErrorNote error={data.error} />
      {first?.count === 0 && (
        <p className="rounded-lg border bg-background p-6 text-muted-foreground">
          {month || subject || search ? "Nothing matches." : "No homework or diary notes yet."}
        </p>
      )}
      <ul className="space-y-3">
        {posts.map((post) => (
          <HomeworkItem key={post.id} post={post} filePath={(file) => `/parent/children/${id}/homework/${post.id}/attachments/${file}/`}>
            <ChildSide childId={id} post={post} />
          </HomeworkItem>
        ))}
      </ul>
      {data.hasNextPage && (
        <Button variant="outline" disabled={data.isFetchingNextPage} onClick={() => void data.fetchNextPage()}>
          {data.isFetchingNextPage ? "Loading…" : "Show older"}
        </Button>
      )}
    </div>
  );
}

/** Whether it was done, what the teacher said, and questions to the teacher. */
function ChildSide({ childId, post }: { childId: string; post: ChildHomework }) {
  const queryClient = useQueryClient();
  const [open, setOpen] = useState(false);
  const ask = useMutation({
    mutationFn: (text: string) => api.post(`/parent/children/${childId}/homework/${post.id}/message/`, { text }),
    onSuccess: () => {
      setOpen(false);
      toast({ title: "Sent to the teacher" });
      void queryClient.invalidateQueries({ queryKey: ["parent-homework", childId] });
    },
  });

  function submit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const text = String(new FormData(e.currentTarget).get("text") ?? "").trim();
    if (text) ask.mutate(text);
  }

  const status = HOMEWORK_STATUS[post.status];
  return (
    <div className="space-y-2 border-t pt-2">
      {status && <span className={cn("inline-block rounded-md px-2 py-1 text-sm font-medium", status.style)}>{status.label}</span>}
      {post.comment && <p className="text-sm"><span className="font-medium">Teacher:</span> {post.comment}</p>}
      {post.messages.length > 0 && (
        <ul className="space-y-1">
          {post.messages.map((m) => (
            <li key={m.id} className="rounded-md bg-muted p-2 text-sm">
              <span className="font-medium">{m.from_parent ? "You" : "Teacher"}</span>{" "}
              <span className="text-xs text-muted-foreground">{formatDate(m.created_at)}</span>
              <span className="block whitespace-pre-line">{m.text}</span>
            </li>
          ))}
        </ul>
      )}
      {open ? (
        <form onSubmit={submit} className="flex flex-wrap gap-2">
          <Input name="text" aria-label="Your question" maxLength={500} autoFocus className="min-w-0 flex-1" />
          <Button type="submit" disabled={ask.isPending}>Send</Button>
          <div className="w-full"><ErrorNote error={ask.error} /></div>
        </form>
      ) : (
        <Button variant="ghost" size="sm" onClick={() => setOpen(true)}>Ask the teacher</Button>
      )}
    </div>
  );
}
