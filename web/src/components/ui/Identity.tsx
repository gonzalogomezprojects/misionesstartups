import { external } from "@/lib/validation";
import { ArrowUpRight } from "lucide-react";
export function Logo({ name }: { name: string }) {
  const letters = name
    .split(" ")
    .map((s) => s[0])
    .join("")
    .slice(0, 2);
  return (
    <span aria-hidden className={"logo logo-" + (name.charCodeAt(0) % 5)}>
      {letters}
    </span>
  );
}
export function ExternalLink({
  url,
  children,
}: {
  url?: string | null;
  children: string;
}) {
  return external.safeParse(url).success ? (
    <a className="btn" href={url!} target="_blank" rel="noopener noreferrer">
      {children}
      <ArrowUpRight size={17} />
    </a>
  ) : null;
}
