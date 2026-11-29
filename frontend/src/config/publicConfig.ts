/**
 * What the server says before login (GET /api/public-config): demo mode on/off, the Google Maps BROWSER key
 * (public and referrer-locked, served at runtime so it isn't baked into the bundle), and which features have
 * their server keys set. Fetched once per page load; a failure means "no demo, no runtime key".
 */
import { getApiBaseUrl } from './apiConfig';

export interface PublicConfig {
  demoMode: boolean;
  mapsBrowserKey: string;
  features: Record<string, boolean>;
}

const EMPTY: PublicConfig = { demoMode: false, mapsBrowserKey: '', features: {} };
let pending: Promise<PublicConfig> | null = null;

export function getPublicConfig(): Promise<PublicConfig> {
  if (!pending) {
    pending = fetch(`${getApiBaseUrl()}/api/public-config`, { credentials: 'include' })
      .then((res) => (res.ok ? res.json() : EMPTY))
      .then((data) => ({
        demoMode: data?.demoMode === true,
        mapsBrowserKey: typeof data?.mapsBrowserKey === 'string' ? data.mapsBrowserKey.trim() : '',
        features: data?.features && typeof data.features === 'object' ? data.features : {},
      }))
      .catch(() => EMPTY);
  }
  return pending;
}
