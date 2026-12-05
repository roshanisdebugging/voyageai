import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import { ReduxProvider } from './store';
import { CACHE_STORAGE_KEY } from './store/cache/persist';
import { VOICE_LANGUAGE_KEY } from './voice/voiceLanguage';
import { VOICE_ENGINE_KEY } from './voice/voiceEngine';
import { ASSISTANT_PANEL_KEY, ITINERARY_PANEL_KEY, MAP_PANEL_KEY, SETTINGS_PANEL_KEY } from './components/tour-guide/assistantPanelPref';
import './styles/index.css';
import App from './App.tsx';

// Wipe legacy browser storage on load, preserving only the theme, the voice language, the versioned Redux cache,
// the per-browser voice engine override (voice/voiceEngine.ts) and whether the desktop assistant panel is open (generally, and on the itinerary, map and Settings).
// (The store module has already hydrated from CACHE_STORAGE_KEY by the time this runs, since ES
// imports are hoisted, so that key must survive or reloads would lose the cache.)
if (typeof window !== 'undefined') {
  try {
    const keep: Record<string, string> = {};
    for (const key of ['cruiser_theme', VOICE_LANGUAGE_KEY, CACHE_STORAGE_KEY, VOICE_ENGINE_KEY, ASSISTANT_PANEL_KEY, ITINERARY_PANEL_KEY, MAP_PANEL_KEY, SETTINGS_PANEL_KEY]) {
      const value = window.localStorage?.getItem(key);
      if (value !== null && value !== undefined) keep[key] = value;
    }
    window.localStorage?.clear();
    for (const [key, value] of Object.entries(keep)) {
      window.localStorage?.setItem(key, value);
    }
    window.sessionStorage?.clear();
  } catch {
    /* ignore */
  }
}

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <ReduxProvider>
      <App />
    </ReduxProvider>
  </StrictMode>,
);
