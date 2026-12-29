import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";

import { Field, NativeSelect } from "@/components/Field";
import { ErrorNote, Panel } from "@/components/Panel";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { sectionLabel, useSections } from "@/lib/academics";
import { api } from "@/lib/api";
import { useAuth } from "@/lib/auth";
import { formatDate } from "@/lib/labels";
import type { Paginated } from "@/lib/types";
import { openPdf } from "@/pages/staff/fees/receipt";

import { downloadFile, type Bonafide } from "./api";

export function Bonafides() {
  const { can } = useAuth();
  const queryClient = useQueryClient();
  const [search, setSearch] = useState("");
  const list = useQuery({
    queryKey: ["bonafide", search],
    queryFn: () => api.get<Paginated<Bonafide>>("/certificates/bonafide/", { search, page_size: 100 }),
  });
  const print = useMutation({ mutationFn: (id: number) => openPdf(`/certificates/bonafide/${id}/pdf/`) });
  const cancel = useMutation({
    mutationFn: ({ id, reason }: { id: number; reason: string }) => api.post(`/certificates/bonafide/${id}/cancel/`, { reason }),
    onSuccess: () => void queryClient.invalidateQueries({ queryKey: ["bonafide"] }),
  });
  return (
    <div className="space-y-3">
      <p className="text-sm text-muted-foreground">To issue one, open the student's page and use "Print".</p>
      <Input aria-label="Search by name, admission number or certificate number" placeholder="Search name, adm. no. or certificate no."
        className="h-10 w-80" value={search} onChange={(e) => setSearch(e.target.value)} />
      <ErrorNote error={list.error ?? print.error ?? cancel.error} />
      <ul className="space-y-2">
        {list.data?.results.map((c) => (
          <li key={c.id} className="flex flex-wrap items-center justify-between gap-2 rounded-lg border bg-background p-3">
            <div className="text-sm">
              <p className="font-medium">{c.student_name} <span className="font-normal text-muted-foreground">· {c.admission_number} · {c.class_label}</span></p>
              <p className="text-muted-foreground">{c.number} · {formatDate(c.issued_on)} · {c.purpose}</p>
              {c.cancelled_at && <p className="text-muted-foreground">Cancelled: {c.cancel_reason}</p>}
            </div>
            <div className="flex items-center gap-2">
              {c.cancelled_at && <Badge variant="outline">Cancelled</Badge>}
              {can("bonafide.issue") && <Button size="sm" variant="outline" onClick={() => print.mutate(c.id)}>Print</Button>}
              {can("bonafide.cancel") && !c.cancelled_at && (
                <Button size="sm" variant="ghost" onClick={() => {
                  const reason = window.prompt(`Why is ${c.number} being cancelled?`)?.trim();
                  if (reason) cancel.mutate({ id: c.id, reason });
                }}>Cancel</Button>
              )}
            </div>
          </li>
        ))}
        {list.data?.results.length === 0 && (
          <li className="rounded-lg border bg-background p-6 text-center text-muted-foreground">No bonafide certificates.</li>
        )}
      </ul>
    </div>
  );
}

/** Choose a section of the current session, or everyone ("" means nothing chosen yet). */
function SectionSelect({ value, onChange }: { value: string; onChange: (value: string) => void }) {
  const { sections } = useSections();
  return (
    <Field label="Class" required className="w-64">
      <NativeSelect value={value} onChange={(e) => onChange(e.target.value)}>
        <option value="">Choose</option>
        <option value="all">Whole school</option>
        {sections.data?.map((s) => <option key={s.id} value={s.id}>{sectionLabel(s)}</option>)}
      </NativeSelect>
    </Field>
  );
}

export function IdCards() {
  const [section, setSection] = useState("");
  const print = useMutation({
    mutationFn: () => openPdf(`/certificates/id-cards/?${section === "all" ? "all=1" : `section=${section}`}`),
  });
  return (
    <Panel title="Identity cards">
      <p className="text-sm text-muted-foreground">
        Nine cards to an A4 page, 54 x 86 mm each. Print at 100% (not "fit to page") and cut along the lines. Photos and blood group
        come from the student records.
      </p>
      <div className="flex flex-wrap items-end gap-2">
        <SectionSelect value={section} onChange={setSection} />
        <Button onClick={() => print.mutate()} disabled={!section || print.isPending}>Print cards</Button>
      </div>
      <ErrorNote error={print.error} />
    </Panel>
  );
}

export function Register() {
  const pdf = useMutation({ mutationFn: () => openPdf("/certificates/admission-register/") });
  const xlsx = useMutation({
    mutationFn: () => downloadFile("/certificates/admission-register/?download=xlsx", "admission-register.xlsx"),
  });
  return (
    <Panel title="Admission register">
      <p className="text-sm text-muted-foreground">Every child ever admitted, in S.R. number order.</p>
      <div className="flex flex-wrap gap-2">
        <Button onClick={() => pdf.mutate()} disabled={pdf.isPending}>Print (PDF)</Button>
        <Button variant="outline" onClick={() => xlsx.mutate()} disabled={xlsx.isPending}>Download (Excel)</Button>
      </div>
      <ErrorNote error={pdf.error ?? xlsx.error} />
    </Panel>
  );
}

export function UdiseExport() {
  const { can } = useAuth();
  const [section, setSection] = useState("");
  const query = section && section !== "all" ? `?section=${section}` : "";
  const xlsx = useMutation({ mutationFn: () => downloadFile(`/udise/export/${query}`, "udise.xlsx") });
  const forms = useMutation({ mutationFn: () => openPdf(`/udise/consent-forms/${query}`) });
  return (
    <Panel title="UDISE+ and APAAR">
      <p className="text-sm text-muted-foreground">
        The Excel file lists each child's details in the order of the UDISE+ form, with a second sheet of what is still missing. It
        holds full Aadhaar numbers, so keep it safe and delete it after use. Only the principal and admin can download it.
      </p>
      <div className="flex flex-wrap items-end gap-2">
        <SectionSelect value={section} onChange={setSection} />
        {can("students.view_sensitive") && (
          <Button onClick={() => xlsx.mutate()} disabled={!section || xlsx.isPending}>Download for UDISE+</Button>
        )}
        <Button variant="outline" onClick={() => forms.mutate()} disabled={!section || forms.isPending}>Print APAAR consent forms</Button>
      </div>
      <ErrorNote error={xlsx.error ?? forms.error} />
    </Panel>
  );
}
