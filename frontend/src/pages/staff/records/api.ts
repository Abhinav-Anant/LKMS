import { fetchFileUrl } from "@/lib/api";

/** Save a protected file, such as a spreadsheet, to the person's downloads. */
export async function downloadFile(path: string, filename: string) {
  const url = await fetchFileUrl(path);
  const link = document.createElement("a");
  link.href = url;
  link.download = filename;
  link.click();
  window.setTimeout(() => URL.revokeObjectURL(url), 60_000);
}

export interface RteClaim {
  id: number;
  session: number;
  instalment: number;
  claimed_amount: string;
  claimed_on: string;
  reference: string;
  received_amount: string | null;
  received_on: string | null;
}

export interface RteSeat {
  id: number;
  student: number;
  student_name: string;
  admission_number: string;
  entry_session_name: string;
  entry_class_name: string;
  application_reference: string;
  documents_verified_on: string | null;
  documents_verified_by: string;
  is_open: boolean;
  ended_on: string | null;
  end_reason: string;
}

export interface RteRow extends RteSeat {
  class_label: string;
  class_fee: string | null;
  entitlement: string | null;
  claimed: string;
  received: string;
  unpaid_invoices: string;
  days_present: number;
  days_marked: number;
  past_last_free_class: boolean;
  claims: RteClaim[];
}

export interface RteSummary {
  session: number;
  session_name: string;
  unit_cost: string | null;
  rows: RteRow[];
}

export interface Bonafide {
  id: number;
  student_name: string;
  admission_number: string;
  class_label: string;
  number: string;
  purpose: string;
  issued_on: string;
  cancelled_at: string | null;
  cancel_reason: string;
}
