/** Who the signed-in person is, without claiming anything that isn't known. */

/** Registration stores this stock photo of a stranger as everyone's avatar: it is not the user's photo. */
const STOCK_AVATAR = 'photo-1535713875002-d1d0cf377fde';

export const ownPhoto = (url?: string | null): string | null => (url && !url.includes(STOCK_AVATAR) ? url : null);

export function displayName(profile?: { firstName?: string; lastName?: string } | null, email?: string): string {
  const name = [profile?.firstName, profile?.lastName].map((p) => p?.trim()).filter(Boolean).join(' ');
  return name || email?.split('@')[0] || '—';
}

export function initials(name: string): string {
  const words = name.split(/\s+/).filter((w) => /[\p{L}\p{N}]/u.test(w));
  const picked = words.length > 1 ? [words[0], words[words.length - 1]] : words;
  return picked.map((w) => [...w][0].toUpperCase()).join('') || '?';
}
