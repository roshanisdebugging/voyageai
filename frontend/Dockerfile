# Stage 1: Build Vite / React app
FROM node:20-alpine AS build
WORKDIR /app

# same-origin (default): the app calls the API and WebSockets on the address the page was opened from,
# so one build works on localhost, a domain and a tunnel. A full URL still works for a separate API host.
# No keys are passed in: the Google Maps browser key comes from the server at runtime (/api/public-config).
ARG VITE_API_BASE_URL=same-origin
ENV VITE_API_BASE_URL=$VITE_API_BASE_URL
ENV VITE_API_URL=$VITE_API_BASE_URL
# The voice test transcript panel (testing only). Off unless explicitly "true"; build-time, so changing it
# needs a rebuild: docker compose up -d --build frontend
ARG VITE_VOICE_TEST_TRANSCRIPT=false
ENV VITE_VOICE_TEST_TRANSCRIPT=$VITE_VOICE_TEST_TRANSCRIPT

COPY package*.json ./
RUN npm ci --no-audit --no-fund

# .dockerignore keeps .env* out, so a local dev .env (ngrok / localhost URLs) never reaches the build
COPY . .
RUN npm run build

# Stage 2: Serve via Nginx
FROM nginx:1.27-alpine
WORKDIR /usr/share/nginx/html

# Clear existing static assets
RUN rm -rf ./*

# Copy built production assets
COPY --from=build /app/dist .

# Copy custom nginx configuration for SPA routing
COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
