import { useSearchParams } from "react-router-dom";

import { Button } from "@/components/ui/button";
import { useAuth } from "@/lib/auth";

import { LeaveRequests, MyLeave } from "./Leave";
import { Register } from "./Register";
import { Substitutes } from "./Substitutes";

export default function Team() {
  const { can } = useAuth();
  const [params, setParams] = useSearchParams();
  const tabs = [
    { key: "mine", label: "My leave", show: can("leave.apply"), view: <MyLeave /> },
    { key: "register", label: "Staff attendance", show: can("staff_attendance.manage"), view: <Register /> },
    { key: "substitutes", label: "Substitutes", show: can("substitutes.manage"), view: <Substitutes /> },
    { key: "requests", label: "Leave requests", show: can("leave.approve"), view: <LeaveRequests /> },
  ].filter((t) => t.show);
  const current = tabs.find((t) => t.key === params.get("tab")) ?? tabs[0];

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-bold">Attendance and leave</h1>
      <div className="flex flex-wrap gap-2" role="tablist" aria-label="Attendance and leave">
        {tabs.map((t) => (
          <Button key={t.key} role="tab" aria-selected={t === current} variant={t === current ? "default" : "outline"} size="sm"
            onClick={() => setParams({ tab: t.key }, { replace: true })}>
            {t.label}
          </Button>
        ))}
      </div>
      {current?.view}
    </div>
  );
}
