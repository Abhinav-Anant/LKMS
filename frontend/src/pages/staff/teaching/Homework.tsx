import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState, type FormEvent } from "react";
import { Link, useParams } from "react-router-dom";

import { Field, NativeSelect } from "@/components/Field";
import { HomeworkItem } from "@/components/HomeworkItem";
import { ErrorNote, Panel } from "@/components/Panel";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { toast } from "@/hooks/use-toast";
import { ApiError, api } from "@/lib/api";
import { useAuth } from "@/lib/auth";
import { todayISO } from "@/lib/labels";
import type { HomeworkPost, MySection, Paginated, Subject } from "@/lib/types";

export default function Homework() {
  const { sectionId } = useParams();
  const { can, user } = useAuth();
  const queryClient = useQueryClient();
  const key = ["homework", sectionId];
  const posts = useQuery({ queryKey: key, queryFn: () => api.get<Paginated<HomeworkPost>>("/homework/", { section: sectionId }) });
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
  const create = useMutation({
    mutationFn: (body: Record<string, unknown>) => api.post<HomeworkPost>("/homework/", body),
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
    create.mutate(
      {
        section: Number(sectionId),
        kind: data.get("kind"),
        subject: data.get("subject") || null,
        date: data.get("date"),
        due_date: data.get("due_date") || null,
        title: data.get("title"),
        body: data.get("body"),
        send_whatsapp: data.get("whatsapp") === "on",
      },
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
      <ErrorNote error={posts.error ?? remove.error} />
      <ul className="space-y-3">
        {posts.data?.results.map((p) => (
          <HomeworkItem key={p.id} post={p}>
            <div className="flex flex-wrap items-center gap-2 text-xs text-muted-foreground">
              <span>{p.created_by_name ?? "School"}</span>
              {p.whatsapp_queued_at && <Badge variant="secondary">WhatsApp</Badge>}
              {can("homework.post") && (seesAll || p.created_by === user?.id) && (
                <Button variant="ghost" size="sm" className="text-destructive" disabled={remove.isPending}
                  onClick={() => window.confirm(`Delete "${p.title}"?`) && remove.mutate(p.id)}>
                  Delete
                </Button>
              )}
            </div>
          </HomeworkItem>
        ))}
        {posts.data?.results.length === 0 && <li className="rounded-lg border bg-background p-6 text-center text-muted-foreground">Nothing posted yet.</li>}
      </ul>
    </div>
  );
}
