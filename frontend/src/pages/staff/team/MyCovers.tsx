import { useQuery } from "@tanstack/react-query";
import { Link } from "react-router-dom";

import { ErrorNote, Panel } from "@/components/Panel";
import { Button } from "@/components/ui/button";
import { api } from "@/lib/api";

import type { MyCover } from "./api";

/** Today's substitute periods for the signed-in teacher. Renders nothing when there are none. */
export function MyCovers() {
  const covers = useQuery({ queryKey: ["my-covers"], queryFn: () => api.get<MyCover[]>("/staff/my-covers/") });
  if (covers.error) return <ErrorNote error={covers.error} />;
  if (!covers.data?.length) return null;
  return (
    <Panel title="Classes you are covering today">
      <ul className="divide-y">
        {covers.data.map((c) => (
          <li key={c.id} className="flex flex-wrap items-center justify-between gap-2 py-2">
            <span>
              <span className="font-medium">Period {c.period_number} · {c.section_label}</span> · {c.subject}
              <span className="block text-sm text-muted-foreground">{c.start_time.slice(0, 5)}, for {c.absent_name}</span>
            </span>
            {c.takes_attendance && (
              <Button asChild size="sm" variant="outline">
                <Link to={`/staff/classes/${c.section}/attendance`}>Take attendance</Link>
              </Button>
            )}
          </li>
        ))}
      </ul>
    </Panel>
  );
}
