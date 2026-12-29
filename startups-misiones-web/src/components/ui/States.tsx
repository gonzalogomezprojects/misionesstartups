import { Inbox, LoaderCircle } from "lucide-react";
export function ErrorState({ retry }: { retry: () => void }) {
  return (
    <div role="alert" className="panel">
      <h2>No pudimos cargar los datos</h2>
      <p>Verificá la conexión e intentá de nuevo.</p>
      <button className="btn" onClick={retry}>
        Reintentar
      </button>
    </div>
  );
}
export function EmptyState({ children }: { children: React.ReactNode }) {
  return (
    <div className="panel flex items-center gap-3" role="status">
      <Inbox />
      {children}
    </div>
  );
}
export function LoadingState() {
  return (
    <p role="status" className="flex gap-2 py-8">
      <LoaderCircle className="motion-safe:animate-spin" />
      Cargando…
    </p>
  );
}
