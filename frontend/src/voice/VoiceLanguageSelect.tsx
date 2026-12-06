import React from 'react';
import { nextVoiceLanguage, voiceLanguageOption, type VoiceLanguage } from './voiceLanguage';
import { useVoiceLanguage, useVoiceLanguageOptions } from './useVoiceLanguage';

/** Settings: Auto / हिन्दी / English / বাংলা as one row of buttons (each at least 44 px; wraps on narrow screens). */
export const VoiceLanguageSegmented: React.FC<{ id?: string }> = ({ id = 'voice-language' }) => {
  const [value, setValue] = useVoiceLanguage();
  const options = useVoiceLanguageOptions();
  return (
    <div role="radiogroup" aria-labelledby={`${id}-label`} className="flex flex-wrap gap-1.5">
      {options.map(opt => (
        <button
          key={opt.id}
          type="button"
          role="radio"
          aria-checked={value === opt.id}
          aria-label={opt.spoken}
          onClick={() => setValue(opt.id as VoiceLanguage)}
          className={`min-h-11 min-w-11 rounded-[14px] border px-3 text-xs font-bold transition-colors ${
            value === opt.id
              ? 'border-(--itinerary-accent) bg-(--itinerary-accent-surface) text-(--itinerary-accent)'
              : 'border-(--itinerary-control-border) bg-(--color-surface-elevated) text-(--itinerary-muted) hover:border-(--itinerary-accent)'
          }`}
        >
          {opt.label}
          {opt.beta && <span className="ml-1 text-[10px] font-semibold uppercase opacity-70">beta</span>}
        </button>
      ))}
    </div>
  );
};

/** By the mic: a small 44 px button showing the current choice; a tap moves to the next one. */
export const VoiceLanguageChip: React.FC<{ style?: React.CSSProperties; className?: string }> = ({ style, className = '' }) => {
  const [value, setValue] = useVoiceLanguage();
  const options = useVoiceLanguageOptions();
  const current = voiceLanguageOption(value, options);
  const next = voiceLanguageOption(nextVoiceLanguage(value, options), options);
  return (
    <button
      type="button"
      data-voice-language
      onClick={() => setValue(next.id as VoiceLanguage)}
      aria-label={`Voice language: ${current.spoken}. Tap for ${next.spoken}.`}
      title={`Voice language: ${current.spoken}`}
      className={`min-h-11 min-w-11 rounded-full border border-(--itinerary-control-border) bg-(--color-surface) px-2.5 text-xs font-bold text-(--itinerary-accent) shadow-sm press-scale ${className}`}
      style={style}
    >
      {current.short}
    </button>
  );
};
