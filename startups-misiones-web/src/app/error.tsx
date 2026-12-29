"use client";
import { ErrorState } from "@/components/ui/States";
export default function ErrorPage() {
  return (
    <div className="wrap page">
      <ErrorState retry={() => window.location.reload()} />
    </div>
  );
}
