# Frontend image: serves frontend/ with nginx and proxies /api to the backend.
# Build context is the project root (applied-ai-application-example/):
#   docker build -f deployment/docker/frontend.Dockerfile -t applied-ai-frontend .
FROM nginx:1.27-alpine

COPY deployment/docker/nginx.conf /etc/nginx/conf.d/default.conf
COPY frontend/ /usr/share/nginx/html/

# Inside the container the browser reaches the API through the same origin (see nginx.conf),
# so the API base URL is relative instead of the local-dev http://127.0.0.1:8000.
RUN printf 'window.APP_CONFIG = { apiBaseUrl: "/api/v1" };\n' > /usr/share/nginx/html/config.js

EXPOSE 80
