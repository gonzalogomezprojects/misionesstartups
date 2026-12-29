import { detail } from "@/lib/api/server";
import { JobDetail } from "@/components/jobs/Jobs";
export default async function Vacancy({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  return (
    <div className="wrap page narrow">
      <JobDetail job={await detail("jobs", (await params).id)} />
    </div>
  );
}
