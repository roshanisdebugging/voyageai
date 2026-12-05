import { useEffect } from 'react';

/**
 * Desktop: tells the stylesheet where the orb's messages go (status, "Heard", note, Confirm card), because the mic
 * button renders them with fixed positions. `center`: under the orb; `side`: starting at the anchor's left edge;
 * `rail`: the panel is folded, so the stylesheet keeps them clear of the page (header and bottom corner);
 * `above`: centred over the anchor (the Guide screen's composer).
 */
export function useVoiceAnchor(anchor: HTMLElement | null, mode: 'center' | 'side' | 'rail' | 'above') {
  useEffect(() => {
    if (!anchor) return;
    const body = document.body;
    const update = () => {
      const r = anchor.getBoundingClientRect();
      body.dataset.voiceAnchor = mode;
      body.style.setProperty('--voice-x', `${Math.round(mode === 'center' || mode === 'above' ? r.left + r.width / 2 : r.left)}px`);
      body.style.setProperty('--voice-y', `${Math.round(r.top)}px`);
    };
    update();
    const observer = new ResizeObserver(update);
    observer.observe(anchor);
    observer.observe(body);
    // The orb's neighbours can move it without resizing it (the panel centres its content): watch them and scrolling.
    for (const el of anchor.parentElement?.children ?? []) observer.observe(el);
    void document.fonts?.ready.then(() => { if (anchor.isConnected) update(); });
    window.addEventListener('scroll', update, true);
    window.addEventListener('resize', update);
    document.addEventListener('transitionend', update);
    return () => {
      observer.disconnect();
      window.removeEventListener('scroll', update, true);
      window.removeEventListener('resize', update);
      document.removeEventListener('transitionend', update);
      delete body.dataset.voiceAnchor;
      body.style.removeProperty('--voice-x');
      body.style.removeProperty('--voice-y');
    };
  }, [anchor, mode]);
}
