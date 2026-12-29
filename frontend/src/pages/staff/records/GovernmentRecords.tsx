import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState, type FormEvent } from "react";

import { Field, NativeSelect } from "@/components/Field";
import { ErrorNote, Panel } from "@/components/Panel";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { toast } from "@/hooks/use-toast";
import { useSessions } from "@/lib/academics";
import { api } from "@/lib/api";
import { useAuth } from "@/lib/auth";
import { formatDate, todayISO } from "@/lib/labels";
import type { Paginated, SchoolClass, StudentDetail } from "@/lib/types";
import { openPdf } from "@/pages/staff/fees/receipt";

import type { RteSeat } from "./api";

/** The student page's ID card, certificate, RTE and UDISE+/APAAR panels. */
export function GovernmentRecords({ student }: { student: StudentDetail }) {
  const { can } = useAuth();
  return (
    <>
      <Printing student={student} />
      {can("rte.view") && <RtePanel student={student} />}
      <Udise student={student} />
    </>
  );
}

function Printing({ student }: { student: StudentDetail }) {
  const { can } = useAuth();
  const queryClient = useQueryClient();
  const [purpose, setPurpose] = useState("");
  const card = useMutation({ mutationFn: () => openPdf(`/certificates/id-cards/?student=${student.id}`) });
  const form = useMutation({ mutationFn: () => openPdf(`/udise/consent-forms/?student=${student.id}`) });
  const bonafide = useMutation({
    mutationFn: async () => {
      const made = await api.post<{ id: number; number: string }>("/certificates/bonafide/", { student: student.id, purpose });
      setPurpose("");
      void queryClient.invalidateQueries({ queryKey: ["bonafide"] });
      toast({ title: `${made.number} issued. Print it from Certificates if it did not open.` });
      await openPdf(`/certificates/bonafide/${made.id}/pdf/`);
    },
  });
  if (student.status !== "active") return null;
  return (
    <Panel title="Print">
      <div className="flex flex-wrap gap-2">
        <Button variant="outline" size="sm" onClick={() => card.mutate()} disabled={card.isPending}>ID card</Button>
        <Button variant="outline" size="sm" onClick={() => form.mutate()} disabled={form.isPending}>APAAR consent form</Button>
      </div>
      {can("bonafide.issue") && (
        <form className="flex flex-wrap items-end gap-2" onSubmit={(e) => { e.preventDefault(); bonafide.mutate(); }}>
          <Field label="Bonafide certificate: purpose" required className="min-w-72 flex-1" hint="e.g. Opening a bank account">
            <Input value={purpose} onChange={(e) => setPurpose(e.target.value)} maxLength={150} />
          </Field>
          <Button type="submit" size="sm" disabled={!purpose.trim() || bonafide.isPending}>Issue and print</Button>
        </form>
      )}
      <ErrorNote error={card.error ?? form.error ?? bonafide.error} />
    </Panel>
  );
}

function RtePanel({ student }: { student: StudentDetail }) {
  const { can } = useAuth();
  const queryClient = useQueryClient();
  const sessions = useSessions();
  const classes = useQuery({
    queryKey: ["classes"],
    queryFn: () => api.get<Paginated<SchoolClass>>("/academics/classes/", { page_size: 100 }),
  });
  const seats = useQuery({
    queryKey: ["rte", "seat", student.id],
    queryFn: () => api.get<Paginated<RteSeat>>("/rte/seats/", { student: student.id }),
  });
  const seat = seats.data?.results[0];
  const [adding, setAdding] = useState(false);
  const [reason, setReason] = useState("");
  const done = (title: string) => {
    setAdding(false);
    setReason("");
    void queryClient.invalidateQueries({ queryKey: ["rte"] });
    void queryClient.invalidateQueries({ queryKey: ["student", String(student.id)] });
    toast({ title });
  };
  const open = useMutation({
    mutationFn: (form: Record<string, unknown>) => api.post("/rte/seats/", { ...form, student: student.id }),
    onSuccess: () => done("Marked as an RTE student"),
  });
  const end = useMutation({
    mutationFn: () => api.post(`/rte/seats/${seat?.id}/end/`, { reason }),
    onSuccess: () => done("RTE seat ended"),
  });
  function submit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const form: Record<string, unknown> = Object.fromEntries(new FormData(e.currentTarget));
    if (!form.documents_verified_on) delete form.documents_verified_on;
    open.mutate(form);
  }
  const admittedSession = sessions.data?.find((s) => s.start_date <= student.admission_date && student.admission_date <= s.end_date);
  const currentSession = sessions.data?.find((s) => s.is_current);

  return (
    <Panel title="Right to Education (RTE)">
      {seat?.is_open ? (
        <div className="space-y-2 text-sm">
          <p>
            <span className="font-medium">Studies free under RTE.</span> Joined {seat.entry_class_name}, {seat.entry_session_name}.
            {seat.application_reference && ` RTE no. ${seat.application_reference}.`}
            {seat.documents_verified_on && ` Documents checked ${formatDate(seat.documents_verified_on)} by ${seat.documents_verified_by || "staff"}.`}
          </p>
          {can("rte.manage") && (
            <div className="flex flex-wrap items-end gap-2">
              <Field label="Reason for ending the seat" required className="min-w-64">
                <Input value={reason} onChange={(e) => setReason(e.target.value)} maxLength={200} />
              </Field>
              <Button size="sm" variant="outline" disabled={!reason.trim() || end.isPending}
                onClick={() => window.confirm("End this RTE seat? Fees will be charged again.") && end.mutate()}>End seat</Button>
            </div>
          )}
        </div>
      ) : (
        <div className="space-y-2 text-sm">
          <p>Not on an RTE seat.{seat?.ended_on && ` The earlier seat ended ${formatDate(seat.ended_on)}: ${seat.end_reason}`}</p>
          {can("rte.manage") && !adding && <Button size="sm" variant="outline" onClick={() => setAdding(true)}>Mark as RTE student</Button>}
          {adding && sessions.data && classes.data && (
            <form onSubmit={submit} className="grid gap-2 sm:grid-cols-2">
              <Field label="Session the child joined under RTE" required>
                <NativeSelect name="entry_session" defaultValue={admittedSession?.id ?? currentSession?.id}>
                  {sessions.data.map((s) => <option key={s.id} value={s.id}>{s.name}</option>)}
                </NativeSelect>
              </Field>
              <Field label="Class joined" required>
                <NativeSelect name="entry_class" defaultValue={classes.data.results.find((c) => c.name === student.admitted_in_class_name)?.id}>
                  {classes.data.results.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
                </NativeSelect>
              </Field>
              <Field label="RTE portal application number"><Input name="application_reference" maxLength={50} /></Field>
              <Field label="Documents checked on"><Input name="documents_verified_on" type="date" max={todayISO()} /></Field>
              <Field label="Documents checked by"><Input name="documents_verified_by" maxLength={100} /></Field>
              <div className="sm:col-span-2"><Button type="submit" size="sm" disabled={open.isPending}>Save</Button></div>
            </form>
          )}
        </div>
      )}
      <ErrorNote error={seats.error ?? open.error ?? end.error} />
    </Panel>
  );
}

type Profile = Record<string, string | number | boolean | null>;
interface Consent {
  id: number;
  decision_label: string;
  signed_by: string;
  relationship: string;
  signed_on: string;
  proof_last4: string;
}
interface UdiseData {
  profile: Profile;
  consents: Consent[];
  apaar_status: "not_asked" | "given" | "refused" | "withdrawn";
}

type Kind = "text" | "number" | "yesno" | [string, string][];
const FIELDS: [string, string, Kind][] = [
  ["pen", "PEN (11 digits)", "text"],
  ["apaar_id", "APAAR ID (12 digits)", "text"],
  ["name_as_per_aadhaar", "Name as per Aadhaar", "text"],
  ["medium", "Medium of instruction", "text"],
  ["minority", "Minority group", [["1", "Muslim"], ["2", "Christian"], ["3", "Sikh"], ["4", "Buddhist"], ["5", "Parsi"], ["6", "Jain"], ["7", "Not applicable"]]],
  ["bpl", "Below poverty line", "yesno"],
  ["aay", "Antyodaya (AAY) family", "yesno"],
  ["ews_disadvantaged", "EWS or disadvantaged group", "yesno"],
  ["cwsn", "Child with special needs", "yesno"],
  ["impairment_type", "Type of impairment", "text"],
  ["disability_percent", "Disability %", "number"],
  ["udid_number", "UDID number", "text"],
  ["out_of_school", "Was out of school before", "yesno"],
  ["height_cm", "Height (cm)", "number"],
  ["weight_kg", "Weight (kg)", "number"],
  ["distance", "Distance from school", [["1", "Under 1 km"], ["2", "1 to 3 km"], ["3", "3 to 5 km"], ["4", "Over 5 km"]]],
  ["parent_education", "Parent's highest education", [["1", "Primary"], ["2", "Upper primary"], ["3", "Secondary"], ["4", "Higher secondary"], ["5", "Above higher secondary"], ["6", "No schooling"]]],
];
const YES_NO: [string, string][] = [["true", "Yes"], ["false", "No"]];
const APAAR_STATUS = { not_asked: "Parent not asked yet", given: "Parent consented", refused: "Parent refused", withdrawn: "Parent withdrew consent" };

function Udise({ student }: { student: StudentDetail }) {
  const { can } = useAuth();
  const queryClient = useQueryClient();
  const key = ["udise", student.id];
  const data = useQuery({ queryKey: key, queryFn: () => api.get<UdiseData>(`/udise/students/${student.id}/`) });
  const [mode, setMode] = useState<"" | "details" | "consent">("");
  const done = (result: UdiseData) => {
    queryClient.setQueryData(key, result);
    setMode("");
    toast({ title: "Saved" });
  };
  const save = useMutation({ mutationFn: (body: Profile) => api.patch<UdiseData>(`/udise/students/${student.id}/`, body), onSuccess: done });
  const consent = useMutation({
    mutationFn: (body: Record<string, unknown>) => api.post<UdiseData>(`/udise/students/${student.id}/consent/`, body),
    onSuccess: done,
  });

  function submitDetails(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const form = new FormData(e.currentTarget);
    const body: Profile = {};
    for (const [name, , kind] of FIELDS) {
      const value = String(form.get(name) ?? "").trim();
      if (kind === "yesno") body[name] = value === "" ? null : value === "true";
      else if (kind === "number") body[name] = value === "" ? null : Number(value);
      else body[name] = value;
    }
    save.mutate(body);
  }

  const profile = data.data?.profile;
  return (
    <Panel title="UDISE+ and APAAR">
      {data.data && profile && (
        <>
          <p className="text-sm">
            PEN <span className="font-mono">{profile.pen || "not recorded"}</span> · APAAR ID{" "}
            <span className="font-mono">{profile.apaar_id || "not recorded"}</span> · {APAAR_STATUS[data.data.apaar_status]}
          </p>
          {data.data.consents.length > 0 && (
            <ul className="text-sm text-muted-foreground">
              {data.data.consents.map((c) => (
                <li key={c.id}>
                  {formatDate(c.signed_on)}: {c.decision_label}, signed by {c.signed_by} ({c.relationship})
                  {c.proof_last4 && `, ID ending ${c.proof_last4}`}
                </li>
              ))}
            </ul>
          )}
          {can("students.edit") && (
            <div className="flex flex-wrap gap-2">
              <Button size="sm" variant="outline" onClick={() => setMode(mode === "details" ? "" : "details")}>Edit UDISE+ details</Button>
              <Button size="sm" variant="outline" onClick={() => setMode(mode === "consent" ? "" : "consent")}>Record APAAR answer</Button>
            </div>
          )}
          {mode === "details" && (
            <form onSubmit={submitDetails} className="grid gap-2 border-t pt-2 sm:grid-cols-3">
              {FIELDS.map(([name, label, kind]) => (
                <Field key={name} label={label} error={save.error && "fieldErrors" in save.error ? (save.error.fieldErrors as Record<string, string[]>)[name] : undefined}>
                  {typeof kind === "string" && kind !== "yesno" ? (
                    <Input name={name} type={kind} defaultValue={String(profile[name] ?? "")} />
                  ) : (
                    <NativeSelect name={name} defaultValue={String(profile[name] ?? "")}>
                      <option value="">Not recorded</option>
                      {(kind === "yesno" ? YES_NO : (kind as [string, string][])).map(([v, l]) => <option key={v} value={v}>{l}</option>)}
                    </NativeSelect>
                  )}
                </Field>
              ))}
              <div className="sm:col-span-3"><Button type="submit" size="sm" disabled={save.isPending}>Save details</Button></div>
            </form>
          )}
          {mode === "consent" && (
            <form
              onSubmit={(e) => { e.preventDefault(); consent.mutate(Object.fromEntries(new FormData(e.currentTarget))); }}
              className="grid gap-2 border-t pt-2 sm:grid-cols-3"
            >
              <Field label="What the parent decided" required>
                <NativeSelect name="decision" defaultValue="">
                  <option value="" disabled>Choose</option>
                  <option value="given">Consent given</option>
                  <option value="refused">Refused</option>
                  {data.data.apaar_status === "given" && <option value="withdrawn">Consent withdrawn</option>}
                </NativeSelect>
              </Field>
              <Field label="Signed by" required><Input name="signed_by" maxLength={100} /></Field>
              <Field label="Relationship" required><Input name="relationship" maxLength={30} /></Field>
              <Field label="ID shown">
                <NativeSelect name="proof_type" defaultValue="">
                  <option value="">None</option>
                  <option value="aadhaar">Aadhaar</option>
                  <option value="pan">PAN</option>
                  <option value="voter">Voter ID</option>
                  <option value="licence">Driving licence</option>
                </NativeSelect>
              </Field>
              <Field label="Last 4 characters of that ID" hint="Never the full number"><Input name="proof_last4" maxLength={4} /></Field>
              <Field label="Date signed" required><Input name="signed_on" type="date" defaultValue={todayISO()} max={todayISO()} /></Field>
              <div className="sm:col-span-3"><Button type="submit" size="sm" disabled={consent.isPending}>Save answer</Button></div>
            </form>
          )}
        </>
      )}
      <ErrorNote error={data.error ?? save.error ?? consent.error} />
    </Panel>
  );
}
