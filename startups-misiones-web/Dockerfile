FROM node:22-bookworm-slim AS build
WORKDIR /app
ENV NEXT_TELEMETRY_DISABLED=1
RUN npm install -g pnpm@11.20.0
COPY package.json pnpm-lock.yaml pnpm-workspace.yaml ./
COPY startups-misiones-web/package.json ./startups-misiones-web/
COPY startups-misiones-api/package.json ./startups-misiones-api/
RUN pnpm install --frozen-lockfile
COPY startups-misiones-web ./startups-misiones-web
RUN pnpm build

FROM node:22-bookworm-slim
WORKDIR /app
ENV NODE_ENV=production NEXT_TELEMETRY_DISABLED=1 HOSTNAME=0.0.0.0 PORT=3000
COPY --from=build --chown=node:node /app/startups-misiones-web/.next/standalone ./
COPY --from=build --chown=node:node /app/startups-misiones-web/public ./startups-misiones-web/public
COPY --from=build --chown=node:node /app/startups-misiones-web/.next/static ./startups-misiones-web/.next/static
USER node
EXPOSE 3000
CMD ["node", "startups-misiones-web/server.js"]
