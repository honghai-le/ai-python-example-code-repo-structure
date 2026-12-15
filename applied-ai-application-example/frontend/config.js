// Runtime configuration for the frontend.
// Local development: the backend runs on its own port (uvicorn server:app --reload).
// Docker: deployment/docker/frontend.Dockerfile overwrites this file with "/api/v1",
// so the browser calls the API through the nginx proxy on the same origin.
window.APP_CONFIG = {
  apiBaseUrl: "http://127.0.0.1:8000/api/v1",
};
