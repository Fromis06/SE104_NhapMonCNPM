import { API_BASE_URL } from "../config.js";
import { resetSessionState, setUser, store } from "../state/store.js";

const SAFE_METHODS = new Set(["GET", "HEAD", "OPTIONS"]);
const NO_REFRESH_PATHS = new Set(["/auth/login", "/auth/refresh"]);

let pendingRefreshPromise = null;

export class ApiError extends Error {
  constructor(message, { status = 0, code = "REQUEST_ERROR", details = null } = {}) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.code = code;
    this.details = details;
  }
}

function buildUrl(path, query) {
  const normalizedPath = path.startsWith("/") ? path : `/${path}`;
  const url = new URL(`${API_BASE_URL}${normalizedPath}`, window.location.origin);
  if (query) {
    for (const [key, value] of Object.entries(query)) {
      if (value !== undefined && value !== null && value !== "") {
        url.searchParams.set(key, String(value));
      }
    }
  }
  return url.toString();
}

async function parseResponseBody(response) {
  if (response.status === 204) {
    return null;
  }
  const contentType = response.headers.get("content-type") || "";
  if (contentType.includes("application/json")) {
    return response.json();
  }
  return null;
}

function toApiError(status, payload) {
  if (payload && typeof payload === "object" && payload.error) {
    const { code, message, details } = payload.error;
    let displayMessage = message || "Yêu cầu không thành công.";
    if (Array.isArray(details) && details.length > 0 && details[0].message) {
      displayMessage = `${displayMessage} (${details[0].message})`;
    }
    return new ApiError(displayMessage, {
      status,
      code: code || "API_ERROR",
      details: details || null,
    });
  }
  return new ApiError(`Lỗi kết nối máy chủ (HTTP ${status}).`, {
    status,
    code: "HTTP_ERROR",
  });
}

export async function refreshSessionToken() {
  if (!pendingRefreshPromise) {
    pendingRefreshPromise = (async () => {
      const response = await fetch(buildUrl("/auth/refresh"), {
        method: "POST",
        credentials: "include",
        headers: { Accept: "application/json" },
      });
      const payload = await parseResponseBody(response);
      if (!response.ok) {
        throw toApiError(response.status, payload);
      }
      setUser(payload);
      return payload;
    })().finally(() => {
      pendingRefreshPromise = null;
    });
  }
  return pendingRefreshPromise;
}

export async function apiRequest(
  path,
  { method = "GET", body, query, skipAuthRefresh = false } = {}
) {
  const upperMethod = method.toUpperCase();
  const headers = { Accept: "application/json" };

  if (body !== undefined) {
    headers["Content-Type"] = "application/json";
  }

  if (!SAFE_METHODS.has(upperMethod) && !NO_REFRESH_PATHS.has(path) && store.user?.csrf_token) {
    headers["X-CSRF-Token"] = store.user.csrf_token;
  }

  let response;
  try {
    response = await fetch(buildUrl(path, query), {
      method: upperMethod,
      credentials: "include",
      headers,
      body: body !== undefined ? JSON.stringify(body) : undefined,
    });
  } catch {
    throw new ApiError("Không thể kết nối tới máy chủ Backend.", {
      status: 0,
      code: "NETWORK_ERROR",
    });
  }

  if (response.status === 401 && !skipAuthRefresh && !NO_REFRESH_PATHS.has(path)) {
    try {
      await refreshSessionToken();
      return apiRequest(path, { method: upperMethod, body, query, skipAuthRefresh: true });
    } catch {
      resetSessionState();
      if (typeof store.onSessionExpired === "function") {
        store.onSessionExpired();
      }
    }
  }

  const payload = await parseResponseBody(response);
  if (!response.ok) {
    throw toApiError(response.status, payload);
  }
  return payload;
}
