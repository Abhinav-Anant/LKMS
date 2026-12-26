import type { ReactNode } from "react";

import { Badge } from "@/components/ui/badge";
import { formatDate } from "@/lib/labels";
import type { ParentHomework } from "@/lib/types";

export function HomeworkItem({ post, children }: { post: ParentHomework; children?: ReactNode }) {
  return (
    <li className="space-y-1 rounded-lg border bg-background p-4">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h3 className="font-semibold">{post.title}</h3>
        <div className="flex gap-1">
          <Badge variant="outline">{post.kind_label}</Badge>
          {post.subject_name && <Badge variant="secondary">{post.subject_name}</Badge>}
        </div>
      </div>
      <p className="text-xs text-muted-foreground">
        {formatDate(post.date)}{post.due_date ? ` · due ${formatDate(post.due_date)}` : ""}
      </p>
      {post.body && <p className="whitespace-pre-line text-sm">{post.body}</p>}
      {children}
    </li>
  );
}
