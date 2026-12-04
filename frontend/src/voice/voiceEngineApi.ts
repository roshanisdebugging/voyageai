/**
 * GET /api/voice/engine (backend livekit_voice/token_route.py): which mic this user gets. Kept apart from
 * voiceEngine.ts so that file stays loadable in node tests (no app config there).
 */
import { getApiBaseUrl, getDefaultFetchOptions } from '../config/apiConfig';
import { readServerAnswer, type ServerAnswer } from './voiceEngine';

export async function askVoiceEngine(): Promise<ServerAnswer> {
  try {
    const res = await fetch(`${getApiBaseUrl()}/api/voice/engine`, { ...getDefaultFetchOptions(), method: 'GET' });
    let body: unknown = null;
    try {
      body = res.status === 200 ? await res.json() : null;
    } catch {
      body = null;
    }
    return readServerAnswer(res.status, body);
  } catch {
    return 'failed';   // network: normal
  }
}
