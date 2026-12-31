import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState, type FormEvent } from "react";
import { Link, useParams, useSearchParams } from "react-router-dom";

import { Field, NativeSelect } from "@/components/Field";
import { HomeworkItem } from "@/components/HomeworkItem";
import { ErrorNote, Panel } from "@/components/Panel";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { toast } from "@/hooks/use-toast";
import { shrinkImage } from "@/lib/files";
import { ApiError, api } from "@/lib/api";
import { useAuth } from "@/lib/auth";
import { todayISO } from "@/lib/labels";
import type { HomeworkPost, MySection, Paginated, Subject } from "@/lib/types";
import { HomeworkRegister } from "@/pages/staff/teaching/HomeworkRegister";

export default function Homework() {
  const { sectionId } = useParams();
  const { can, user } = useAuth();
  const queryClient = useQueryClient();
  const [params] = useSearchParams();
  const [search, setSearch] = useState("");
  const [from, setFrom] = useState("");
  const [to, setTo] = useState("");
  const [page, setPage] = useState(1);
  const [open, setOpen] = useState<number | null>(Number(params.get("post")) || null);
  const key = ["homework", sectionId];
  const posts = useQuery({
    queryKey: [...key, search, from, to, page],
    queryFn: () => api.get<Paginated<HomeworkPost>>("/homework/", { section: sectionId, search, date__gte: from, date__lte: to, page }),
    placeholderData: (previous) => previous,
  });
  const sections = useQuery({ queryKey: ["my-sections"], queryFn: () => api.get<MySection[]>("/academics/my-sections/") });
  const section = sections.data?.find((s) => String(s.id) === sectionId);
  const seesAll = user?.role === "admin" || user?.role === "principal";
  // Admin, principal and the class teacher may post for any subject; others only for their own.
  const anySubject = seesAll || Boolean(section?.is_class_teacher);
  const allSubjects = useQuery({
    queryKey: ["subjects"],
    queryFn: () => api.get<Subject[] | Paginated<Subject>>("/academics/subjects/"),
    enabled: anySubject,
  });
  const subjects: { id: number; name: string }[] = anySubject
    ? Array.isArray(allSubjects.data) ? allSubjects.data : allSubjects.data?.results ?? []
    : section?.subjects ?? [];

  const [fieldErrors, setFieldErrors] = useState<Record<string, string[]>>({});
  const upload = async (postId: number, files: File[]) => {
    for (const file of files) {
      const body = new FormData();
      body.append("file", await shrinkImage(file));
      await api.post(`/homework/${postId}/attachments/`, body);
    }
  };
  const failedUpload = (err: unknown) =>
    toast({ title: "The file was not attached", description: err instanceof Error ? err.message : undefined, variant: "destructive" });
  const attach = useMutation({
    mutationFn: ({ id, files }: { id: number; files: File[] }) => upload(id, files),
    onError: failedUpload,
    onSettled: () => queryClient.invalidateQueries({ queryKey: key }),
  });
  const detach = useMutation({
    mutationFn: ({ id, file }: { id: number; file: number }) => api.delete(`/homework/${id}/attachments/${file}/`),
    onSettled: () => queryClient.invalidateQueries({ queryKey: key }),
  });
  const create = useMutation({
    mutationFn: async ({ body, files }: { body: Record<string, unknown>; files: File[] }) => {
      const post = await api.post<HomeworkPost>("/homework/", body);
      // The post is saved even if a file fails, so say so and let the teacher add it again below.
      await upload(post.id, files).catch(failedUpload);
      return post;
    },
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: key });
      setFieldErrors({});
      toast({ title: "Posted" });
    },
    onError: (err) => setFieldErrors(err instanceof ApiError ? err.fieldErrors : {}),
  });
  const remove = useMutation({
    mutationFn: (id: number) => api.delete(`/homework/${id}/`),
    onSuccess: () => void queryClient.invalidateQueries({ queryKey: key }),
  });

  function submit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const form = e.currentTarget;
    const data = new FormData(form);
    const files = data.getAll("files").filter((f): f is File => f instanceof File && f.size > 0).slice(0, 5);
    create.mutate(
      { files, body: {
        section: Number(sectionId),
        kind: data.get("kind"),
        subject: data.get("subject") || null,
        date: data.get("date"),
        due_date: data.get("due_date") || null,
        title: data.get("title"),
        body: data.get("body"),
        send_whatsapp: data.get("whatsapp") === "on",
      } },
      { onSuccess: () => form.reset() },
    );
  }

  return (
    <div className="space-y-6">
      <Link to="/staff/classes" className="text-sm text-primary underline-offset-4 hover:underline">← My classes</Link>
      <h1 className="text-2xl font-bold">Homework and diary {section ? `· ${section.label}` : ""}</h1>
      {can("homework.post") && (
        <Panel title="New post">
          <form onSubmit={submit} className="grid gap-3 sm:grid-cols-2">
            <Field label="Type" required>
              <NativeSelect name="kind">
                <option value="homework">Homework</option>
                <option value="diary">Class diary</option>
              </NativeSelect>
            </Field>
            <Field label="Subject" required={!anySubject} error={fieldErrors.subject}>
              <NativeSelect name="subject">
                {anySubject && <option value="">Whole class (no subject)</option>}
                {subjects.map((s) => <option key={s.id} value={s.id}>{s.name}</option>)}
              </NativeSelect>
            </Field>
            <Field label="Class day" required error={fieldErrors.date}>
              <Input type="date" name="date" defaultValue={todayISO()} max={todayISO()} />
            </Field>
            <Field label="Due date" error={fieldErrors.due_date}>
              <Input type="date" name="due_date" />
            </Field>
            <Field label="Title" required className="sm:col-span-2" error={fieldErrors.title}>
              <Input name="title" maxLength={150} />
            </Field>
            <Field label="Details" className="sm:col-span-2" error={fieldErrors.body}>
              <Textarea name="body" rows={4} maxLength={4000} />
            </Field>
            <Field label="Photos or PDFs (up to 5)" className="sm:col-span-2">
              <Input type="file" name="files" multiple accept="application/pdf,image/jpeg,image/png" />
            </Field>
            <label className="flex items-start gap-2 text-sm sm:col-span-2">
              <input type="checkbox" name="whatsapp" className="mt-0.5 h-4 w-4 accent-primary" />
              <span>
                Also send to parents on WhatsApp
                <span className="block text-muted-foreground">One message for each child, with the child's name.</span>
              </span>
            </label>
            <div className="space-y-2 sm:col-span-2">
              <ErrorNote error={create.error} />
              <Button type="submit" disabled={create.isPending}>{create.isPending ? "Posting…" : "Post"}</Button>
            </div>
          </form>
        </Panel>
      )}
      <div className="grid gap-2 sm:grid-cols-3">
        <Input type="search" aria-label="Search" placeholder="Search past homework" value={search}
          onChange={(e) => { setSearch(e.target.value); setPage(1); }} />
        <label className="flex items-center gap-2 text-sm">
          From <Input type="date" value={from} onChange={(e) => { setFrom(e.target.value); setPage(1); }} />
        </label>
        <label className="flex items-center gap-2 text-sm">
          To <Input type="date" value={to} onChange={(e) => { setTo(e.target.value); setPage(1); }} />
        </label>
      </div>
      <ErrorNote error={posts.error ?? remove.error ?? detach.error} />
      <ul className="space-y-3">
        {posts.data?.results.map((p) => {
          const mine = can("homework.post") && (seesAll || p.created_by === user?.id);
          return (
            <HomeworkItem key={p.id} post={p} filePath={(file) => `/homework/${p.id}/attachments/${file}/`}>
              <div className="flex flex-wrap items-center gap-2 text-xs text-muted-foreground">
                <span>{p.created_by_name ?? "School"}</span>
                {p.whatsapp_queued_at && <Badge variant="secondary">WhatsApp</Badge>}
                <span>
                  Seen by {p.seen_count}
                  {p.kind === "homework" && ` · ${p.done_count} done · ${p.incomplete_count} incomplete · ${p.not_done_count} not done`}
                </span>
                {p.question_count > 0 && <Badge>{p.question_count} to answer</Badge>}
              </div>
              <div className="flex flex-wrap items-center gap-2">
                {(p.can_mark || user?.role === "office") && (
                  <Button size="sm" aria-expanded={open === p.id} onClick={() => setOpen(open === p.id ? null : p.id)}>
                    {open === p.id ? "Close" : p.kind === "homework" ? "Check homework" : "Comments and questions"}
                  </Button>
                )}
                {mine && (
                  <>
                    <Button asChild variant="outline" size="sm">
                      <label className="cursor-pointer">
                        {attach.isPending ? "Attaching…" : "Attach file"}
                        <input type="file" className="sr-only" accept="application/pdf,image/jpeg,image/png" disabled={attach.isPending}
                          onChange={(e) => {
                            const files = Array.from(e.target.files ?? []);
                            if (files.length) attach.mutate({ id: p.id, files });
                            e.target.value = "";
                          }} />
                      </label>
                    </Button>
                    {p.attachments.map((f) => (
                      <Button key={f.id} variant="ghost" size="sm" disabled={detach.isPending}
                        onClick={() => window.confirm(`Remove "${f.name}"?`) && detach.mutate({ id: p.id, file: f.id })}>
                        Remove {f.name}
                      </Button>
                    ))}
                    <Button variant="ghost" size="sm" className="text-destructive" disabled={remove.isPending}
                      onClick={() => window.confirm(`Delete "${p.title}"?`) && remove.mutate(p.id)}>
                      Delete
                    </Button>
                  </>
                )}
              </div>
              {open === p.id && <HomeworkRegister post={p} />}
            </HomeworkItem>
          );
        })}
        {posts.data?.results.length === 0 && (
          <li className="rounded-lg border bg-background p-6 text-center text-muted-foreground">
            {search || from || to ? "Nothing matches." : "Nothing posted yet."}
          </li>
        )}
      </ul>
      {posts.data && (posts.data.previous || posts.data.next) && (
        <div className="flex gap-2">
          <Button variant="outline" size="sm" disabled={!posts.data.previous} onClick={() => setPage(page - 1)}>Newer</Button>
          <Button variant="outline" size="sm" disabled={!posts.data.next} onClick={() => setPage(page + 1)}>Older</Button>
        </div>
      )}
    </div>
  );
}
