import { Paperclip } from "lucide-react";
import type { ReactNode } from "react";

import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { toast } from "@/hooks/use-toast";
import { formatDate } from "@/lib/labels";
import type { ParentHomework } from "@/lib/types";
import { openPdf } from "@/pages/staff/fees/receipt";

interface Props {
  post: ParentHomework;
  /** API path of one of the post's files. */
  filePath: (fileId: number) => string;
  children?: ReactNode;
}

export function HomeworkItem({ post, filePath, children }: Props) {
  return (
    <li className="space-y-2 rounded-lg border bg-background p-4">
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
      {post.attachments.length > 0 && (
        <ul className="flex flex-wrap gap-2">
          {post.attachments.map((file) => (
            <li key={file.id}>
              <Button type="button" variant="outline" size="sm"
                onClick={() => openPdf(filePath(file.id)).catch(() => toast({ title: "Could not open the file", variant: "destructive" }))}>
                <Paperclip className="mr-1 h-4 w-4" aria-hidden="true" />
                <span className="max-w-48 truncate">{file.name}</span>
              </Button>
            </li>
          ))}
        </ul>
      )}
      {children}
    </li>
  );
}
