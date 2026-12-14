# EduFlex frontend: Angular 20 production build, served as static files by Nginx on port 80.
# API calls go to /api on the same origin; the gateway (../nginx/default.conf) routes them to the backend.
#   docker build -t eduflex/frontend .

FROM node:22-slim AS build
WORKDIR /src
COPY package.json package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY . .
# npm run build runs the prebuild step (scripts/set-env.js), which writes
# src/environments/environment.ts from these values, then scripts/build.js,
# which builds with --base-href from BASE_HREF (.env is not in the context).
# An empty API_BASE means <BASE_HREF>api.
ARG BASE_HREF=/
ARG API_BASE=
ENV BASE_HREF=$BASE_HREF API_BASE=$API_BASE PRODUCTION=true
RUN npm run build

FROM nginx:1.27-alpine
# Drop nginx's own index.html and 50x.html: only the app's files are served
RUN rm -rf /usr/share/nginx/html/*
COPY nginx/spa.conf /etc/nginx/conf.d/default.conf
COPY --from=build /src/dist/frontend/browser /usr/share/nginx/html
EXPOSE 80
HEALTHCHECK --interval=15s --timeout=3s --retries=3 CMD wget -q -O /dev/null http://127.0.0.1/ || exit 1
