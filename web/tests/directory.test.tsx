// @vitest-environment jsdom
import { it, expect } from "vitest";
import { render, screen } from "@testing-library/react";
import { StartupProfile } from "@/components/startups/Startups";
import { filters } from "@/components/ui/Directory";
it("shows authorized founders and keeps stage in the URL", () => {
  expect(filters({ stage: "Idea" }).stage).toBe("Idea");
  render(
    <StartupProfile
      startup={{
        id: "1",
        slug: "selva",
        name: "Selva",
        city: "Oberá",
        category: "Software",
        description: "Demo",
        active_jobs: 0,
        founders: [{ id: "2", full_name: "Ana Demo", role: "CTO" }],
      }}
    />,
  );
  expect(screen.getByText("Ana Demo")).toBeTruthy();
});
