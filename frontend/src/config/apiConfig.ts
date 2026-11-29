/**
 * VoyageAI — Centralized API & WebSocket Configuration
 * 
 * TO CHANGE THE BACKEND URL:
 * Update VITE_API_URL, VITE_API_BASE_URL and VITE_WS_URL in `.env`, and
 * `DEFAULT_BACKEND_URL` below (used when the env vars are missing).
 * Test mode: everything runs on http://localhost:8000.
 *
 * VITE_API_BASE_URL=same-origin (the Docker build): API and WebSockets use the page's own address
 * (http -> ws://, https -> wss://), so one build works on localhost, a domain and a tunnel alike.
 */

import axios from 'axios';
import { isAuthEndpoint, notifySessionExpired } from '../auth/sessionExpiry';

export const DEFAULT_BACKEND_URL = 'http://localhost:80';

/**
 * Returns the active HTTP/HTTPS API base URL.
 * Order of precedence:
 * 1. Environment variable (VITE_API_URL or VITE_API_BASE_URL)
 * 2. DEFAULT_BACKEND_URL
 */
/** True when the build asks for the page's own origin (VITE_API_BASE_URL / VITE_API_URL = "same-origin"). */
export const isSameOriginBuild = (): boolean =>
  [import.meta.env.VITE_API_URL, import.meta.env.VITE_API_BASE_URL].some(
    (v) => typeof v === 'string' && v.trim().toLowerCase() === 'same-origin',
  );

export const getApiBaseUrl = (): string => {
  if (isSameOriginBuild() && typeof window !== 'undefined') {
    return window.location.origin.replace(/\/$/, '');
  }
  const envUrl = import.meta.env.VITE_API_URL || import.meta.env.VITE_API_BASE_URL;
  if (envUrl && envUrl.trim().length > 0) {
    return envUrl.trim().replace(/\/$/, '');
  }

  return DEFAULT_BACKEND_URL.replace(/\/$/, '');
};

/**
 * Returns the WebSocket URL (ws:// or wss://) for any given endpoint path.
 */
export const getWsBaseUrl = (endpointPath: string = '/ws/app'): string => {
  const envWsUrl = isSameOriginBuild() ? '' : import.meta.env.VITE_WS_URL || import.meta.env.VITE_WS_BASE_URL;
  let baseWs = '';

  if (envWsUrl && envWsUrl.trim().length > 0) {
    baseWs = envWsUrl.trim().replace(/\/ws\/?$/, '').replace(/\/$/, '');
  } else {
    const apiBase = getApiBaseUrl();
    baseWs = apiBase.replace(/^http/, 'ws').replace(/\/ws\/?$/, '').replace(/\/$/, '');
  }

  const cleanPath = endpointPath.startsWith('/') ? endpointPath : `/${endpointPath}`;
  return baseWs.endsWith(cleanPath) ? baseWs : `${baseWs}${cleanPath}`;
};

/**
 * Default HTTP headers for fetch requests.
 */
export const DEFAULT_HEADERS: Record<string, string> = {
  'Content-Type': 'application/json',
};

let inMemoryToken: string | null = null;

export const setAuthToken = (token: string | null) => {
  inMemoryToken = token;
};

export const getAuthToken = (): string | null => {
  return inMemoryToken;
};

/**
 * Returns HTTP headers for authenticated requests.
 * User identity is bound to the voyageai_session HttpOnly cookie (credentials: 'include')
 * with Bearer Authorization header as an auxiliary layer for cross-site environments.
 */
export const getAuthHeaders = (): Record<string, string> => {
  const headers: Record<string, string> = { ...DEFAULT_HEADERS };
  try {
    const token = getAuthToken();
    if (token && token.trim().length > 0) {
      const cleanToken = token.trim();
      headers['Authorization'] = `Bearer ${cleanToken}`;
      headers['X-Auth-Token'] = cleanToken;
    }
  } catch {
    /* fallback silently */
  }
  return headers;
};

/**
 * Standard fetch options with credentials: 'include' for HttpOnly cookie session handling,
 * and dynamic headers evaluation ensuring Bearer tokens are attached.
 */
export const DEFAULT_FETCH_OPTIONS: RequestInit = {
  credentials: 'include',
  get headers() {
    return getAuthHeaders();
  },
};

/**
 * Helper to get fresh fetch options with auth headers.
 */
export const getDefaultFetchOptions = (): RequestInit => ({
  credentials: 'include',
  headers: getAuthHeaders(),
});

/**
 * fetch() with credentials + auth headers attached, and central 401 handling:
 * a 401 from any non-auth endpoint tells the app the session is gone (caches are purged,
 * user returns to login). Caller-supplied headers win over the defaults.
 */
export const fetchWithAuth = async (input: RequestInfo | URL, init: RequestInit = {}): Promise<Response> => {
  const res = await fetch(input, {
    credentials: 'include',
    ...init,
    headers: { ...getAuthHeaders(), ...((init.headers as Record<string, string> | undefined) ?? {}) },
  });
  if (res.status === 401) {
    const url = typeof input === 'string' ? input : input instanceof URL ? input.href : input.url;
    if (!isAuthEndpoint(url)) notifySessionExpired();
  }
  return res;
};

let axiosInterceptorInstalled = false;

/** Same 401 handling for every axios call (the Redux thunks). Idempotent. */
export const installAxiosAuthInterceptor = (): void => {
  if (axiosInterceptorInstalled) return;
  axiosInterceptorInstalled = true;
  axios.interceptors.response.use(
    (response) => response,
    (error) => {
      if (error?.response?.status === 401 && !isAuthEndpoint(error.config?.url)) {
        notifySessionExpired();
      }
      return Promise.reject(error);
    },
  );
};

