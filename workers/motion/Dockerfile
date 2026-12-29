FROM node:24-bookworm-slim@sha256:57701ab7c5e907b8a28c043c4ae5dad66156fc2016bc05602f07d688cf2c0202 AS base
USER 1000:1000
WORKDIR /home/node
ENV NODE_ENV=production NPM_CONFIG_IGNORE_SCRIPTS=true

FROM base AS deps
COPY --chown=1000:1000 package*.json ./
COPY --chown=1000:1000 archives/ ./archives/
RUN npm cache add --offline --ignore-scripts ./archives/*.tgz && npm ci --offline --ignore-scripts --no-audit --no-fund

FROM base
COPY --from=deps --chown=1000:1000 /home/node/node_modules/ ./node_modules/
COPY --chown=1000:1000 motion.mjs ./
ENTRYPOINT ["node","--max-old-space-size=80","motion.mjs"]
