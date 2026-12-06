import { useEffect, useState, useSyncExternalStore } from 'react';
import { currentVoiceEngine, subscribeVoiceEngine } from './voiceEngine';
import {
  getVoiceLanguage, setVoiceLanguage, VOICE_LANGUAGE_CHANGED, voiceLanguagesFor, type VoiceLanguage, type VoiceLanguageOption,
} from './voiceLanguage';

/** The options the selectors list: the beta languages only while the LiveKit voice is the engine. */
export function useVoiceLanguageOptions(): VoiceLanguageOption[] {
  const engine = useSyncExternalStore(subscribeVoiceEngine, currentVoiceEngine, () => null);
  return voiceLanguagesFor(engine);
}

/** The voice language, kept in step between the mic control and Settings (same tab: an event; the value is stored). */
export function useVoiceLanguage(): [VoiceLanguage, (next: VoiceLanguage) => void] {
  const [value, setValue] = useState<VoiceLanguage>(() => getVoiceLanguage());
  useEffect(() => {
    const onChange = () => setValue(getVoiceLanguage());
    window.addEventListener(VOICE_LANGUAGE_CHANGED, onChange);
    return () => window.removeEventListener(VOICE_LANGUAGE_CHANGED, onChange);
  }, []);
  return [value, next => setValue(setVoiceLanguage(next))];
}
