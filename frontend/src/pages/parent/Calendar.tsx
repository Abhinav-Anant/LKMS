import { useQuery } from "@tanstack/react-query";

import { CalendarList } from "@/components/CalendarList";
import { ErrorNote } from "@/components/Panel";
import { api } from "@/lib/api";
import type { CalendarEntry } from "@/lib/types";

export default function ParentCalendar() {
  const entries = useQuery({ queryKey: ["parent-calendar"], queryFn: () => api.get<CalendarEntry[]>("/parent/calendar/") });
  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-bold">Holidays and events</h1>
      <p className="text-sm text-muted-foreground">The school is also closed every Sunday.</p>
      <ErrorNote error={entries.error} />
      {entries.data && <CalendarList entries={entries.data} />}
    </div>
  );
}
