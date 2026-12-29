import { SearchBar } from "@/components/ui/Directory";
import { MapPin } from "lucide-react";
export function Hero({
  startups,
  jobs,
  sectors,
  q,
  mock,
}: {
  startups: number;
  jobs: number;
  sectors: number;
  q?: string;
  mock: boolean;
}) {
  return (
    <section className="hero">
      <div className="wrap">
        <div className="eyebrow">
          <MapPin size={16} /> Misiones, Argentina{" "}
          {mock && <span>Datos ficticios</span>}
        </div>
        <h1>
          Tu próximo desafío
          <br />
          está en <em>Misiones.</em>
        </h1>
        <p>
          Descubrí startups y oportunidades de trabajo en el ecosistema
          tecnológico de la provincia.
        </p>
        <SearchBar q={q} />
        <div className="stats">
          {[
            [startups, "startups"],
            [jobs, "vacantes"],
            [sectors, "sectores"],
          ].map(([value, name]) => (
            <span key={name}>
              <strong>{value}</strong> {name}
            </span>
          ))}
        </div>
      </div>
    </section>
  );
}
