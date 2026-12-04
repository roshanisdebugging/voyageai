/**
 * How loud the mic is right now, for the desktop orb only: read from the PCM chunks the recorder already produces
 * (the audio itself is not changed). Written straight to CSS, so React doesn't re-render ten times a second.
 */
export function publishMicLevel(chunk: ArrayBuffer): void {
  const orbs = document.querySelectorAll<HTMLElement>('[data-voice-orb] > button');
  if (orbs.length === 0) return;
  const samples = new Int16Array(chunk, 0, chunk.byteLength >> 1);
  let sum = 0;
  for (const s of samples) sum += s * s;
  const rms = samples.length ? Math.sqrt(sum / samples.length) / 32768 : 0;
  // Speech sits around 0.02 to 0.2 RMS: the square root lifts quiet voices into view.
  const level = Math.min(1, Math.sqrt(rms) * 2.2).toFixed(2);
  orbs.forEach((orb) => {
    orb.dataset.micMetered = '';
    orb.style.setProperty('--mic-level', level);
  });
}
