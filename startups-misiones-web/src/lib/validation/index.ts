import { z } from "zod";
const text = z.string().trim().min(1).max(150);
export const id = z.string().regex(/^[a-zA-Z0-9_-]{1,150}$/);
export const external = z.url({ protocol: /^https$/ }).refine((value) => {
  const url = new URL(value);
  return !url.username && !url.password;
});
const common = { description: z.string().trim().min(1).max(5000), city: text };
const founderProfile = z.object({
  full_name: text,
  role: text,
  specialization: text.optional(),
  professional_bio: z.string().max(1000).optional(),
  photo_url: external.optional(),
  linkedin_url: external.optional(),
  github_url: external.optional(),
});
const founder = founderProfile.extend({ authorized: z.literal(true) });
const startup = z.object({
  ...common,
  name: text,
  category: text,
  website: external.optional(),
  stage: text.optional(),
  short_description: text.optional(),
  problem: common.description.optional(),
  solution: common.description.optional(),
  value_proposition: common.description.optional(),
  target_users: common.description.optional(),
  geographic_scope: text.optional(),
  founded_year: z.number().int().min(1800).max(2100).optional(),
  linkedin_url: external.optional(),
  github_url: external.optional(),
  instagram_url: external.optional(),
  logo_url: external.optional(),
  founders: z.array(founder).max(15).optional(),
});
export const publicStartup = startup.extend({
  id,
  slug: id,
  active_jobs: z.number().int().nonnegative(),
  website: external.nullish(),
  founders: z.array(founderProfile.extend({ id })).default([]),
});
export const directoryPage = z.object({
  items: z.array(publicStartup),
  total: z.number().int().nonnegative(),
  page: z.number().int().positive(),
  page_size: z.number().int().positive(),
});
const job = z.object({
  ...common,
  startup_id: id,
  title: text,
  mode: z.enum(["remote", "hybrid", "onsite"]),
  level: z.enum(["junior", "mid", "senior"]),
  technologies: z.array(text).min(1).max(40),
  application_url: external,
});
const contact_email = z.email().max(254);
export const submission = z.discriminatedUnion("type", [
  z.object({ type: z.literal("startup"), contact_email, payload: startup }),
  z.object({ type: z.literal("job"), contact_email, payload: job }),
]);
export const login = z.object({ password: z.string().min(1).max(512) });
