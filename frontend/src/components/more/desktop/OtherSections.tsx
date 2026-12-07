import React, { useEffect, useRef, useState } from 'react';
import { Loader2, Phone, Volume2 } from 'lucide-react';
import { useTheme, type ThemePreference } from '../../../context/ThemeContext';
import { useApp } from '../../../context/AppContext';
import { fetchWithAuth, getApiBaseUrl } from '../../../config/apiConfig';
import type { VoiceLanguage } from '../../../voice/voiceLanguage';
import { useVoiceLanguage, useVoiceLanguageOptions } from '../../../voice/useVoiceLanguage';
import { Row } from './Row';
import { voiceSample } from './settingsModel';

const THEMES: { id: ThemePreference; label: string }[] = [{ id: 'light', label: 'Light' }, { id: 'dark', label: 'Dark' }, { id: 'system', label: 'System' }];

export const AppearanceSection: React.FC = () => {
  const { theme, preference, setTheme } = useTheme();
  return (
    <div className="d-set-rows">
      <Row id="set-theme" label="Theme" description={preference === 'system' ? `Following your device: ${theme} right now.` : 'Remembered in this browser.'}>
        <div role="radiogroup" aria-labelledby="set-theme" className="d-segments">
          {THEMES.map((t) => (
            <button key={t.id} type="button" role="radio" aria-checked={preference === t.id} aria-pressed={preference === t.id} className="d-segment" onClick={() => setTheme(t.id)}>{t.label}</button>
          ))}
        </div>
      </Row>
      <Row label="Preview" description="The look in use is outlined." stacked>
        <div className="d-set-previews" aria-hidden="true">
          {(['light', 'dark'] as const).map((look) => (
            <figure key={look} data-look={look} data-on={theme === look || undefined}>
              <div><i /><b /><b /><em /></div>
              <figcaption>{look === 'light' ? 'Light' : 'Dark'}</figcaption>
            </figure>
          ))}
        </div>
      </Row>
    </div>
  );
};

/** Plays one fixed sentence through the app's speech route, in the chosen voice language. */
const TestVoice: React.FC<{ language: 'auto' | 'hi' | 'en' | 'bn' }> = ({ language }) => {
  const [state, setState] = useState<'idle' | 'loading' | 'playing' | 'failed'>('idle');
  const audio = useRef<HTMLAudioElement | null>(null);
  const turn = useRef(0);
  const stop = () => { turn.current += 1; audio.current?.pause(); audio.current = null; };
  // Another language: the last result no longer applies.
  const [heard, setHeard] = useState(language);
  if (heard !== language) { setHeard(language); setState('idle'); }
  // Leaving the section or changing the language silences a sample.
  useEffect(() => () => stop(), [language]);

  const play = async () => {
    stop();
    const mine = turn.current;
    setState('loading');
    try {
      const sample = voiceSample(language);
      const res = await fetchWithAuth(`${getApiBaseUrl()}/api/tts/synthesize`, {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text: sample.text, target_language_code: sample.code, speaker: 'ritu' }),
      });
      const data = res.ok ? await res.json() : null;
      if (!data?.audio_base64) throw new Error(`no audio (HTTP ${res.status})`);
      if (mine !== turn.current) return;
      const player = new Audio(`data:audio/wav;base64,${data.audio_base64}`);
      audio.current = player;
      player.onended = () => { if (mine === turn.current) setState('idle'); };
      await player.play();
      if (mine === turn.current) setState('playing');
    } catch (err) {
      if (mine !== turn.current) return;
      console.warn('[SETTINGS] test voice failed', err instanceof Error ? err.message : '');
      setState('failed');
    }
  };

  return (
    <div className="d-set-test">
      <button type="button" className="d-btn d-btn-soft" onClick={() => void play()} disabled={state === 'loading'}>
        {state === 'loading' ? <Loader2 className="size-4 animate-spin motion-reduce:animate-none" aria-hidden="true" /> : <Volume2 className="size-4" aria-hidden="true" />}
        {state === 'loading' ? 'Preparing…' : state === 'playing' ? 'Play again' : 'Test voice'}
      </button>
      {state === 'failed' && <p className="d-set-error" role="alert">Couldn’t play the test voice. Please try again.</p>}
    </div>
  );
};

export const VoiceSection: React.FC = () => {
  const [value, setValue] = useVoiceLanguage();
  const options = useVoiceLanguageOptions();
  return (
    <div className="d-set-rows">
      <Row id="set-voice" label="Voice language" description="What the assistant speaks. Auto follows the language you speak. Screens stay in English." stacked>
        <div role="radiogroup" aria-labelledby="set-voice" className="d-segments">
          {options.map((o) => (
            <button key={o.id} type="button" role="radio" aria-checked={value === o.id} aria-pressed={value === o.id} aria-label={o.spoken} title={o.spoken} className="d-segment" onClick={() => setValue(o.id as VoiceLanguage)}>{o.label}{o.beta ? ' · beta' : ''}</button>
          ))}
        </div>
      </Row>
      {(value === 'auto' || value === 'hi' || value === 'en' || value === 'bn') && (
        <Row label="Test voice" description={value === 'auto' ? 'Plays one short sentence. With Auto, it is in English.' : 'Plays one short sentence in this language.'}>
          <TestVoice language={value} />
        </Row>
      )}
    </div>
  );
};

export const HelpSection: React.FC = () => {
  const { setIsEmergencyOpen, openAiAssistant } = useApp();
  return (
    <div className="d-set-rows">
      <Row label="Emergency numbers" description="112 for any emergency, 108 for an ambulance.">
        <div className="d-set-calls">
          <a className="d-btn d-set-call" href="tel:112"><Phone className="size-4" aria-hidden="true" /> 112</a>
          <a className="d-btn d-set-call" href="tel:108"><Phone className="size-4" aria-hidden="true" /> 108</a>
        </div>
      </Row>
      <Row label="Emergency help" description="The nearest police station and hospital, with the helpline.">
        <button type="button" className="d-btn d-btn-soft" onClick={() => setIsEmergencyOpen(true)}>Open</button>
      </Row>
      <Row label="Using Cruiser" description="Ask the assistant how to plan trips or get directions.">
        <button type="button" className="d-btn d-btn-soft" onClick={() => openAiAssistant('How do I use Cruiser to plan trips or get directions?')}>Ask the assistant</button>
      </Row>
    </div>
  );
};
