"use client";
import { Bookmark } from "lucide-react";
import { useSavedJobs } from "@/hooks/useSavedJobs";
export function SavedJobButton({
  id,
  label = false,
}: {
  id: string;
  label?: boolean;
}) {
  const { ids, toggle, failed } = useSavedJobs();
  const saved = ids.includes(id),
    title = saved ? "Quitar de guardadas" : "Guardar vacante";
  return (
    <div>
      <button
        className={label ? "btn outline-btn" : "save"}
        aria-label={title}
        title={title}
        aria-pressed={saved}
        onClick={() => toggle(id)}
      >
        <Bookmark size={20} fill={saved ? "currentColor" : "none"} />
        {label && title}
      </button>
      {failed && (
        <span role="alert">No se pudo guardar en este dispositivo.</span>
      )}
    </div>
  );
}
