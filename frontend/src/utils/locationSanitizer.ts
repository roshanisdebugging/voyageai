/**
 * Location String Sanitizer Utility
 * Cleans up raw GPS strings like "Live Gps (Continuous)", "(Continuous)", "(GPS Live)", "Local Area"
 * into clean, user-friendly geographic names.
 * NEVER returns "Local Area" or "Live GPS", and never invents a town: '' when there is no real name.
 */
export function sanitizeLocationName(raw?: string): string {
  if (!raw) return '';

  const cleaned = raw
    .replace(/live gps|continuous|local area|current area|user location|live position|\(.*?\)/gi, '')
    .replace(/,\s*,/g, ',')
    .replace(/^[\s,]+|[\s,]+$/g, '')
    .trim();

  return cleaned && cleaned.length > 1 ? cleaned : '';
}
