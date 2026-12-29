import { useState } from "react";

import { MessageParents } from "@/components/MessageParents";
import { ErrorNote, Panel } from "@/components/Panel";
import { sectionLabel, useSections } from "@/lib/academics";

/** Message the parents of chosen classes, or of the whole school. */
export function BroadcastPanel() {
  const { sections } = useSections();
  const [everyone, setEveryone] = useState(false);
  const [chosen, setChosen] = useState<number[]>([]);
  const toggle = (id: number) => setChosen((c) => (c.includes(id) ? c.filter((x) => x !== id) : [...c, id]));

  return (
    <Panel title="Message parents">
      <fieldset className="space-y-2 text-sm">
        <legend className="font-medium">Send to</legend>
        <label className="mr-4 inline-flex items-center gap-2">
          <input type="radio" name="to" checked={!everyone} onChange={() => setEveryone(false)} /> Chosen classes
        </label>
        <label className="inline-flex items-center gap-2">
          <input type="radio" name="to" checked={everyone} onChange={() => setEveryone(true)} /> Whole school
        </label>
        {!everyone && (
          <div className="flex flex-wrap gap-x-4 gap-y-2 rounded-md border p-3">
            {sections.data?.map((s) => (
              <label key={s.id} className="inline-flex items-center gap-2">
                <input type="checkbox" checked={chosen.includes(s.id)} onChange={() => toggle(s.id)} /> {sectionLabel(s)}
              </label>
            ))}
          </div>
        )}
      </fieldset>
      <ErrorNote error={sections.error} />
      <MessageParents to={everyone ? { audience: "school" } : { audience: "sections", sections: chosen }} />
    </Panel>
  );
}
