"use client";
import { useState, useEffect } from "react";
import type { Job } from "@/types";
import { Jobs } from "./Jobs";
import { useSavedJobs } from "@/hooks/useSavedJobs";
import { client } from "@/lib/api/client";
import { LoadingState, EmptyState } from "@/components/ui/States";
export function SavedJobs() {
  const { ids, ready, toggle } = useSavedJobs();
  const key = ids.join(",");
  const [data, setData] = useState<{
    key: string;
    jobs: Job[];
    missing: string[];
  }>();
  const [attempt, retry] = useState(0);
  useEffect(() => {
    if (!key) return;
    let active = true;
    const values = key.split(",");
    Promise.allSettled(values.map(client.job)).then((results) => {
      if (!active) return;
      const jobs: Job[] = [],
        missing: string[] = [];
      results.forEach((item, i) =>
        item.status === "fulfilled"
          ? jobs.push(item.value)
          : missing.push(values[i]),
      );
      setData({ key, jobs, missing });
    });
    return () => {
      active = false;
    };
  }, [key, attempt]);
  if (!ready) return <LoadingState />;
  if (!key)
    return (
      <EmptyState>
        Usá el marcador de una vacante para guardarla en este dispositivo.
      </EmptyState>
    );
  if (data?.key !== key) return <LoadingState />;
  return (
    <>
      {data.jobs.length > 0 && <Jobs items={data.jobs} />}
      {data.missing.map((value) => (
        <div key={value} className="panel">
          Vacante #{value} no disponible.{" "}
          <button className="btn" onClick={() => toggle(value)}>
            Quitar
          </button>
        </div>
      ))}
      {data.missing.length > 0 && (
        <button className="btn" onClick={() => retry(attempt + 1)}>
          Reintentar
        </button>
      )}
    </>
  );
}
