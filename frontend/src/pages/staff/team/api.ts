export type StaffStatus = "present" | "late" | "half_day" | "absent" | "leave";

export const STATUS_LABELS: Record<StaffStatus, string> = {
  present: "Present",
  late: "Late",
  half_day: "Half day",
  absent: "Absent",
  leave: "On leave",
};

export interface Member { id: number; name: string; job_title: string; on_register: boolean; has_login: boolean }
export interface RegisterRow { staff: number; name: string; job_title: string; status: StaffStatus | null; note: string; leave: string | null; suggested: StaffStatus | null }
export interface Register { date: string; marked: boolean; can_edit: boolean; working_day: boolean; rows: RegisterRow[] }
export type MonthRow = { staff: number; name: string; job_title: string; marked_days: number; days_worked: number } & Record<StaffStatus, number>;
export interface LeaveType { id: number; name: string; days_per_year: number | null; is_active: boolean }
export interface Leave {
  id: number; staff: number; staff_name: string; leave_type: number; leave_type_name: string; start_date: string; end_date: string;
  half_day: boolean; days: number; reason: string; status: "pending" | "approved" | "rejected" | "cancelled";
  decided_by_name: string; decision_note: string;
}
export interface Balance { leave_type: number; name: string; allowed: number | null; used: number; pending: number; remaining: number | null }
export interface CoverRow {
  section: number; section_label: string; period: number; period_number: number; subject: string; absent_name: string;
  absent_status: StaffStatus; substitute: number | null; free: { id: number; name: string }[];
}
export interface Board { date: string; working_day: boolean; rows: CoverRow[] }
export interface MyCover { id: number; section: number; section_label: string; period_number: number; start_time: string; subject: string; absent_name: string; takes_attendance: boolean }
