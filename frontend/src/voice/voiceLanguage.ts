/**
 * The voice assistant's language, chosen by the user (backend: voice/languages.py).
 *
 * "auto" (default): as before, the assistant answers in the language the user spoke.
 * "hi" / "en" / "bn" (Bengali, beta): STT, the code-written replies, the model and the spoken voice all use that
 * language.
 * Only the voice changes; the app's written screens stay as they are.
 *
 * Kept in the browser (localStorage key VOICE_LANGUAGE_KEY; main.tsx keeps it through its storage wipe) and sent
 * with every voice turn ("start") and every Confirm / Cancel tap. A change applies from the next turn.
 * The account has a profile field `preferredLanguage`, but it is the app's language and is "en" for every account,
 * so using it would silently force English replies on everyone: the voice choice is stored on its own.
 */

import { currentVoiceEngine, type VoiceEngine } from './voiceEngine';

/** Languages offered on every voice engine. */
export type BaseVoiceLanguage = 'auto' | 'hi' | 'en' | 'bn';

export interface VoiceLanguageOption {
  id: string;
  label: string;
  short: string;
  spoken: string;
  /** Written by us, not yet checked by a native speaker: the selectors mark it "beta". */
  beta?: boolean;
}

/**
 * Languages offered ONLY on the LiveKit voice (the backend adds each with a language pack, voice/lang_packs/<code>.py,
 * and marks it livekit_only + beta in voice/languages.py). Tap-to-talk (/ws/voice) never offers them and never sends
 * them. They are ON by default (DEFAULT_BETA_LANGUAGES, the same list as the server's). VITE_VOICE_BETA_LANGUAGES
 * replaces the list; set to an empty value it turns them all off. The server has its own VOICE_BETA_LANGUAGES.
 */
const BETA_CATALOG = {
  ta: { id: 'ta', label: 'தமிழ்', short: 'த', spoken: 'Tamil (beta)', beta: true },
  ml: { id: 'ml', label: 'മലയാളം', short: 'മ', spoken: 'Malayalam (beta)', beta: true },
  te: { id: 'te', label: 'తెలుగు', short: 'తె', spoken: 'Telugu (beta)', beta: true },
  kn: { id: 'kn', label: 'ಕನ್ನಡ', short: 'ಕ', spoken: 'Kannada (beta)', beta: true },
  mr: { id: 'mr', label: 'मराठी', short: 'म', spoken: 'Marathi (beta)', beta: true },
  gu: { id: 'gu', label: 'ગુજરાતી', short: 'ગુ', spoken: 'Gujarati (beta)', beta: true },
  pa: { id: 'pa', label: 'ਪੰਜਾਬੀ', short: 'ਪੰ', spoken: 'Punjabi (beta)', beta: true },
  od: { id: 'od', label: 'ଓଡ଼ିଆ', short: 'ଓ', spoken: 'Odia (beta)', beta: true },
} as const satisfies Record<string, VoiceLanguageOption>;

export const DEFAULT_BETA_LANGUAGES = 'ta,ml,te,kn,mr,gu,pa,od';

/** value: VITE_VOICE_BETA_LANGUAGES. Unset -> the default list; "" -> none. */
export function enabledBeta(
  value: string | undefined = (import.meta as { env?: Record<string, string | undefined> }).env?.VITE_VOICE_BETA_LANGUAGES,
): VoiceLanguageOption[] {
  const wanted = (value ?? DEFAULT_BETA_LANGUAGES).split(',').map(code => code.trim().toLowerCase()).filter(Boolean);
  return Object.values(BETA_CATALOG).filter(option => wanted.includes(option.id));
}

export const LIVEKIT_BETA_LANGUAGES: readonly VoiceLanguageOption[] = enabledBeta();

export type VoiceLanguage = BaseVoiceLanguage | keyof typeof BETA_CATALOG;

export const VOICE_LANGUAGE_KEY = 'cruiser_voice_language';
export const VOICE_LANGUAGE_CHANGED = 'voyage:voice-language';

/** In the order the selectors show them. Labels are each language's own name. */
export const VOICE_LANGUAGES: { id: BaseVoiceLanguage; label: string; short: string; spoken: string; beta?: boolean }[] = [
  { id: 'auto', label: 'Auto', short: 'Auto', spoken: 'Auto (the language you speak)' },
  { id: 'hi', label: 'हिन्दी', short: 'हि', spoken: 'Hindi' },
  { id: 'en', label: 'English', short: 'EN', spoken: 'English' },
  { id: 'bn', label: 'বাংলা', short: 'বা', spoken: 'Bengali (beta)' },
];

/** What the selectors show on an engine: the base languages, plus the beta ones on LiveKit only. */
export function voiceLanguagesFor(engine: VoiceEngine | null | undefined, beta: readonly VoiceLanguageOption[] = LIVEKIT_BETA_LANGUAGES): VoiceLanguageOption[] {
  return engine === 'livekit' ? [...VOICE_LANGUAGES, ...beta] : [...VOICE_LANGUAGES];
}

const isBeta = (value: unknown, beta: readonly VoiceLanguageOption[] = LIVEKIT_BETA_LANGUAGES): boolean => beta.some(o => o.id === value);

/** Anything else (old / tampered storage) -> "auto". */
export function sanitizeVoiceLanguage(value: unknown, beta: readonly VoiceLanguageOption[] = LIVEKIT_BETA_LANGUAGES): VoiceLanguage {
  if (value === 'hi' || value === 'en' || value === 'bn' || value === 'auto') return value;
  return isBeta(value, beta) ? (value as VoiceLanguage) : 'auto';
}

type StorageLike = Pick<Storage, 'getItem' | 'setItem'> | null | undefined;

function storage(): StorageLike {
  try {
    return typeof window !== 'undefined' ? window.localStorage : undefined;
  } catch {
    return undefined;   // blocked storage (private window): the choice lives for this page only
  }
}

let memoryValue: VoiceLanguage = 'auto';

/** A beta language is only ever returned (and so sent) while the LiveKit voice is the engine: tap-to-talk gets "auto". */
function forEngine(value: VoiceLanguage, engine: VoiceEngine | null | undefined, beta: readonly VoiceLanguageOption[]): VoiceLanguage {
  return isBeta(value, beta) && engine !== 'livekit' ? 'auto' : value;
}

export function getVoiceLanguage(
  store: StorageLike = storage(), engine: VoiceEngine | null | undefined = currentVoiceEngine(),
  beta: readonly VoiceLanguageOption[] = LIVEKIT_BETA_LANGUAGES,
): VoiceLanguage {
  try {
    const saved = store?.getItem(VOICE_LANGUAGE_KEY);
    if (saved !== null && saved !== undefined) return forEngine(sanitizeVoiceLanguage(saved, beta), engine, beta);
  } catch {
    /* fall through to the in-memory value */
  }
  return forEngine(memoryValue, engine, beta);
}

export function setVoiceLanguage(value: VoiceLanguage, store: StorageLike = storage()): VoiceLanguage {
  const next = sanitizeVoiceLanguage(value);
  memoryValue = next;
  try {
    store?.setItem(VOICE_LANGUAGE_KEY, next);
  } catch {
    /* kept in memory only */
  }
  try {
    if (typeof window !== 'undefined') window.dispatchEvent(new CustomEvent(VOICE_LANGUAGE_CHANGED, { detail: next }));
  } catch {
    /* no window (tests) */
  }
  return next;
}

/** The small control by the mic: one tap moves to the next option (Auto -> हि -> EN -> বা -> Auto). */
export function nextVoiceLanguage(current: VoiceLanguage, options: readonly VoiceLanguageOption[] = VOICE_LANGUAGES): VoiceLanguage {
  const i = options.findIndex(o => o.id === current);
  return options[(i + 1) % options.length].id as VoiceLanguage;
}

export function voiceLanguageOption(id: VoiceLanguage, options: readonly VoiceLanguageOption[] = [...VOICE_LANGUAGES, ...LIVEKIT_BETA_LANGUAGES]): VoiceLanguageOption {
  return options.find(o => o.id === id) ?? VOICE_LANGUAGES[0];
}
