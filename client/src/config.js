const DEFAULT_API_PORT = "8104";

function resolveApiBaseUrl() {
  const runtimeConfig = window.__APP_CONFIG__;
  if (runtimeConfig && typeof runtimeConfig.apiBaseUrl === "string") {
    return runtimeConfig.apiBaseUrl.replace(/\/+$/, "");
  }
  const host = window.location.hostname;
  if (host === "127.0.0.1" || host === "localhost") {
    return `http://${host}:${DEFAULT_API_PORT}/api/v1`;
  }
  return "/api/v1";
}

export const API_BASE_URL = resolveApiBaseUrl();
export const DEFAULT_PAGE_SIZE = 20;
