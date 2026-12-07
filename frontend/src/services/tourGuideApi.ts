/**
 * VoyageAI — Tour Guide API Service
 * The streamed Jarvis chat and small display helpers.
 */

import { getApiBaseUrl, fetchWithAuth } from '../config/apiConfig';
import { runGuideStream, type GuideStreamHandlers } from './guideStream';

// ── Streamed Jarvis chat: POST /api/tour-guide/chat/stream (Server-Sent Events); logic in guideStream.ts ──
export type { GuideStreamDone, GuideStreamError, GuideStreamHandlers, GuidePlace } from './guideStream';
export { GuideStreamFailure, cleanGuidePlaces } from './guideStream';

/** Sends one Jarvis message and streams the answer (same body, cookie login and 401 handling as the JSON route). */
export function streamTourGuideMessage(
  body: Record<string, unknown>,
  handlers: GuideStreamHandlers = {},
): Promise<'done' | 'error'> {
  return runGuideStream(
    (init) => fetchWithAuth(`${getApiBaseUrl()}/api/tour-guide/chat/stream`, init),
    body,
    handlers,
  );
}

export function formatDistance(meters: number): string {
  if (meters < 1000) return `${meters}m`;
  return `${(meters / 1000).toFixed(1)}km`;
}
