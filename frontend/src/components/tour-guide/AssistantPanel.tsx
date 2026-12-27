import React, { useState, useSyncExternalStore } from 'react';
import { ChevronDown, ChevronUp, MessageSquareText, PanelLeftClose } from 'lucide-react';
import { useTrip } from '../../features/trip/TripContext';
import { VoiceLanguageChip } from '../../voice/VoiceLanguageSelect';
import { useVoiceAnchor } from '../../voice/useVoiceAnchor';
import { setConfirmSlot } from '../../voice/voiceDock';
import { currentVoiceEngine, subscribeVoiceEngine } from '../../voice/voiceEngine';
import { GuideSlot } from './guideDock';

interface Props {
  /** The Guide screen: only the chat, over the whole width (the mic sits in its composer). */
  fill: boolean;
  open: boolean;
  onClose: () => void;
  chatOpen: boolean;
  onToggleChat: () => void;
  micSlotRef: (el: HTMLDivElement | null) => void;
}

/** Things the voice assistant can really do (show a day or a screen, plan a trip), in its three languages. */
const examples = (hasSecondDay: boolean, hasTrip: boolean) => hasTrip
  ? [
      { text: hasSecondDay ? 'Show day 2 of my plan' : 'Show my plan', lang: 'en' },
      { text: 'मेरे खर्चे दिखाओ', lang: 'hi' },
      { text: 'একটা নতুন ট্রিপ প্ল্যান করো', lang: 'bn' },
    ]
  : [
      { text: 'Plan a 3 day trip to Goa', lang: 'en' },
      { text: 'मैप खोलो', lang: 'hi' },
      { text: 'আমার ট্রিপগুলো দেখাও', lang: 'bn' },
    ];

const chipClass = 'shrink-0 !border-0 !bg-[var(--d-soft)] !shadow-none';

/** Desktop: voice first (the orb), the typed Jarvis chat underneath when asked for. */
export const AssistantPanel: React.FC<Props> = ({ fill, open, onClose, chatOpen, onToggleChat, micSlotRef }) => {
  const { currentTrip } = useTrip();
  const typing = useSyncExternalStore(subscribeVoiceEngine, currentVoiceEngine) === 'text';   // no live mic: the orb opens a text input
  const visible = fill || open;
  const showChat = chatOpen;
  const [anchor, setAnchor] = useState<HTMLDivElement | null>(null);
  useVoiceAnchor(visible && !fill ? anchor : null, showChat ? 'side' : 'center');

  if (fill) {
    return (
      <section aria-label="Assistant" className="d-assistant d-assistant-fill">
        <div className="d-assistant-inner">
          <GuideSlot />
        </div>
      </section>
    );
  }

  return (
    <section
      aria-label="Assistant"
      inert={!visible}
      className={`d-assistant ${visible ? '' : 'd-assistant-closed'}`}
    >
      <div className="d-assistant-inner">
        <div className="flex shrink-0 items-center justify-between">
          <p className="px-1 text-xs font-bold uppercase tracking-[0.14em] text-[var(--color-text-secondary)]">Voice</p>
          <button type="button" onClick={onClose} aria-label="Hide assistant" title="Hide assistant" className="d-btn d-btn-plain !min-h-8">
            <PanelLeftClose className="size-4" aria-hidden="true" />
          </button>
        </div>

        <div data-voice-dock className={`d-voice ${showChat ? 'd-voice-compact' : 'd-voice-hero'}`}>
          <div data-voice-orb={showChat ? 'compact' : 'hero'} ref={micSlotRef} />

          {/* Where "Listening", "Thinking" and "Speaking" appear. */}
          <div ref={setAnchor} aria-hidden="true" className={showChat ? 'absolute left-[4.75rem] top-4 h-0 w-0' : 'h-10 w-full shrink-0'} />

          <div className={showChat ? 'min-w-0 flex-1' : 'flex shrink-0 flex-col items-center gap-2'}>
            <h2 className={showChat ? 'text-sm font-extrabold leading-snug text-[var(--color-text-primary)]' : 'max-w-[18rem] text-balance text-[22px] font-extrabold leading-7 text-[var(--color-text-primary)]'}>
              {typing ? 'Type' : 'Speak'} in Hindi, Bengali or English
            </h2>
            <p className={`text-xs leading-4 text-[var(--color-text-secondary)] ${showChat ? 'mt-0.5' : 'max-w-[18rem]'}`}>
              {typing ? "These replies aren't listed in the chat." : "Spoken replies aren't listed in the chat."}
            </p>
            {!showChat && <VoiceLanguageChip className={`mt-1 !min-h-9 !px-4 ${chipClass}`} />}
          </div>
          {showChat && <VoiceLanguageChip className={chipClass} />}

          {!showChat && (
            <div data-voice-examples className="mt-8 w-full max-w-[19rem] shrink-0">
              <p className="mb-2 text-xs font-bold uppercase tracking-[0.12em] text-[var(--color-text-secondary)]">{typing ? 'Try typing' : 'Try saying'}</p>
              <ul className="space-y-2">
                {examples((currentTrip?.totalDays ?? 0) >= 2, Boolean(currentTrip)).map((e) => (
                  <li key={e.lang} lang={e.lang} className="text-sm leading-6 text-[var(--color-text-primary)]">
                    “{e.text}”
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>

        {/* The voice Confirm card's own place, so it never covers the heading or the examples. */}
        <div ref={setConfirmSlot} data-confirm-slot className="shrink-0 empty:hidden" />

        <button type="button" onClick={onToggleChat} aria-expanded={chatOpen} className="d-btn d-btn-soft shrink-0 !justify-between">
          <span className="flex items-center gap-2"><MessageSquareText className="size-4" aria-hidden="true" />{chatOpen ? 'Hide typed chat' : 'Type to Jarvis instead'}</span>
          {chatOpen ? <ChevronDown className="size-4" aria-hidden="true" /> : <ChevronUp className="size-4" aria-hidden="true" />}
        </button>

        {/* Always mounted, so folding the chat never loses the conversation. */}
        <div className={showChat ? 'flex min-h-0 flex-1 flex-col' : 'hidden'}>
          <GuideSlot />
        </div>
      </div>
    </section>
  );
};
