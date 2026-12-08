/**
 * useLiveKitVoice(enabled, inputs): the LiveKit engine's state for MicButton (phase, notice, "Heard:" line), and the
 * page context it sends to the agent ("voice_context"): screen, open trip (a hint the backend ownership-checks),
 * location (only when the browser has granted it), the place page on screen, the voice language.
 * With enabled=false it does nothing at all (no listeners, no download): the websocket mic is untouched.
 */
import { useEffect, useRef, useState, useSyncExternalStore } from 'react';
import { isReviewShowing } from '../reviewState';
import { getScreenPlace } from '../screenPlace';
import { getVoiceLanguage, VOICE_LANGUAGE_CHANGED } from '../voiceLanguage';
import { roundLocation, type VoiceContext } from './liveKitMessages';
import { LIVE_IDLE_STATE, liveKitVoice, loadLiveKit, type LiveState } from './liveKitVoice';

export interface LiveInputs {
  pathname: string;
  tripId: string | null;
  location: { lat: number; lng: number; accuracy_m: number; updatedAt?: number } | null;
}

const noSubscribe = () => () => {};
const idleState = () => LIVE_IDLE_STATE;

/** true / false from the Permissions API; null where it isn't available (then a reading itself means allowed). */
function useGeolocationGranted(enabled: boolean): boolean | null {
  const [granted, setGranted] = useState<boolean | null>(null);
  useEffect(() => {
    if (!enabled || typeof navigator === 'undefined' || !navigator.permissions?.query) return;
    let alive = true;
    let status: PermissionStatus | null = null;
    navigator.permissions.query({ name: 'geolocation' as PermissionName }).then((s) => {
      if (!alive) return;
      status = s;
      setGranted(s.state === 'granted');
      s.onchange = () => setGranted(s.state === 'granted');
    }).catch(() => {});
    return () => {
      alive = false;
      if (status) status.onchange = null;
    };
  }, [enabled]);
  return granted;
}

export function useLiveKitVoice(enabled: boolean, inputs: LiveInputs): LiveState {
  const state = useSyncExternalStore(enabled ? liveKitVoice.subscribe : noSubscribe, enabled ? liveKitVoice.getState : idleState);
  const granted = useGeolocationGranted(enabled);

  const latest = useRef({ inputs, granted });
  useEffect(() => {
    latest.current = { inputs, granted };
  });

  useEffect(() => {
    if (!enabled) return;
    void loadLiveKit().catch(() => {});   // download now, so the tap starts at once (and inside the gesture on iOS)
    liveKitVoice.setContextSource((): VoiceContext => {
      const { inputs: i, granted: g } = latest.current;
      const allowed = g === true || (g === null && !!i.location);   // never asks for location itself
      return {
        // On the wizard's review step "haan" means Proceed (as MicButton's /ws/voice start).
        screen: i.pathname === '/trips/new' && isReviewShowing() ? '/trips/new#review' : i.pathname,
        trip_id: i.tripId,
        location: allowed ? roundLocation(i.location) : null,
        screen_place: i.pathname.startsWith('/details/') ? getScreenPlace() : null,
        voice_language: getVoiceLanguage(),
      };
    });
    const onLanguage = () => liveKitVoice.pushContext();   // a new voice language applies from the next sentence
    window.addEventListener(VOICE_LANGUAGE_CHANGED, onLanguage);
    return () => {
      window.removeEventListener(VOICE_LANGUAGE_CHANGED, onLanguage);
      liveKitVoice.setContextSource(null);
    };
  }, [enabled]);

  // A change during a session goes to the agent at once (unchanged context is not re-sent).
  const loc = roundLocation(inputs.location);
  const locKey = loc ? `${loc.lat},${loc.lng},${loc.accuracy_m},${loc.at ?? ''}` : '';
  useEffect(() => {
    if (enabled) liveKitVoice.pushContext();
  }, [enabled, inputs.pathname, inputs.tripId, locKey, granted]);

  return state;
}
