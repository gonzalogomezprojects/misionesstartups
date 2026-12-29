"use client";
import { useState, useSyncExternalStore } from "react";
import { id } from "@/lib/validation";
const key = "sm:jobs:v1";
function subscribe(listener: () => void) {
  window.addEventListener("storage", listener);
  window.addEventListener("saved-jobs", listener);
  return () => {
    window.removeEventListener("storage", listener);
    window.removeEventListener("saved-jobs", listener);
  };
}
function read() {
  try {
    return localStorage.getItem(key) ?? "[]";
  } catch {
    return "[]";
  }
}
function parse(raw: string): string[] {
  try {
    const data = JSON.parse(raw);
    return Array.isArray(data)
      ? data.filter((i) => id.safeParse(i).success)
      : [];
  } catch {
    return [];
  }
}
export function useSavedJobs() {
  const raw = useSyncExternalStore(subscribe, read, () => null);
  const [failed, setFailed] = useState(false);
  const ids = parse(raw ?? "[]");
  function toggle(value: string) {
    const current = parse(read());
    try {
      localStorage.setItem(
        key,
        JSON.stringify(
          current.includes(value)
            ? current.filter((item) => item !== value)
            : [value, ...current],
        ),
      );
      window.dispatchEvent(new Event("saved-jobs"));
      setFailed(false);
    } catch {
      setFailed(true);
    }
  }
  return { ids, toggle, failed, ready: raw !== null };
}
