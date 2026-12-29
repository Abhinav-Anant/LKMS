import type { ReactNode } from "react";

import { Badge } from "@/components/ui/badge";
import { formatDate, todayISO } from "@/lib/labels";
import type { CalendarEntry } from "@/lib/types";

function dates(entry: CalendarEntry) {
  return entry.start_date === entry.end_date ? formatDate(entry.start_date) : `${formatDate(entry.start_date)} to ${formatDate(entry.end_date)}`;
}

/** Calendar entries split into what is coming and what is over. */
export function CalendarList({ entries, action }: { entries: CalendarEntry[]; action?: (entry: CalendarEntry) => ReactNode }) {
  const today = todayISO();
  const upcoming = entries.filter((e) => e.end_date >= today);
  const past = entries.filter((e) => e.end_date < today).reverse();
  const list = (items: CalendarEntry[]) => (
    <ul className="divide-y rounded-lg border bg-background">
      {items.map((entry) => (
        <li key={entry.id} className="flex flex-wrap items-center justify-between gap-2 p-3">
          <div>
            <span className="font-medium">{entry.title}</span>
            <span className="block text-sm text-muted-foreground">{dates(entry)}</span>
            {entry.description && <span className="block text-sm">{entry.description}</span>}
          </div>
          <div className="flex items-center gap-2">
            <Badge variant={entry.kind === "holiday" ? "default" : "outline"}>{entry.kind_label}</Badge>
            {action?.(entry)}
          </div>
        </li>
      ))}
    </ul>
  );
  return (
    <div className="space-y-4">
      <h2 className="font-semibold">Coming up</h2>
      {upcoming.length ? list(upcoming) : <p className="text-sm text-muted-foreground">Nothing is on the calendar yet.</p>}
      {past.length > 0 && (
        <>
          <h2 className="font-semibold">Earlier</h2>
          {list(past)}
        </>
      )}
    </div>
  );
}
