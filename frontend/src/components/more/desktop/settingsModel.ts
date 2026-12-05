/** Pure rules of the desktop Settings page (SettingsDesktop.tsx); tested by tests/settingsModel.test.mjs. */

export type SectionId = 'profile' | 'preferences' | 'saved' | 'appearance' | 'voice' | 'help';

export const SECTIONS: { id: SectionId; label: string }[] = [
  { id: 'profile', label: 'Profile' },
  { id: 'preferences', label: 'Travel preferences' },
  { id: 'saved', label: 'Saved places' },
  { id: 'appearance', label: 'Appearance' },
  { id: 'voice', label: 'Voice & language' },
  { id: 'help', label: 'Help' },
];

export const sectionPath = (id: SectionId) => `/more/${id}`;

/** The section an address names: "/more" and anything unknown open the profile. */
export function sectionFrom(pathname: string): SectionId {
  const name = /^\/more\/([a-z]+)\/?$/i.exec(pathname)?.[1]?.toLowerCase();
  return SECTIONS.find((s) => s.id === name)?.id ?? 'profile';
}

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

/** "12 November 2026", or null for a missing or unreadable date. */
export function memberSince(iso?: string | null): string | null {
  const date = iso ? new Date(iso) : null;
  if (!date || Number.isNaN(date.getTime())) return null;
  return date.toLocaleDateString('en-IN', { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'Asia/Kolkata' });
}

export type PrefField = 'travelStyles' | 'transportPreferences' | 'dietaryPreferences' | 'foodInterests' | 'activityInterests';
export interface PrefOption { id: string; label: string }
export interface PrefGroup { field: PrefField; label: string; description: string; options: PrefOption[] }

const list = (...pairs: [string, string][]): PrefOption[] => pairs.map(([id, label]) => ({ id, label }));

/** The same choices as the preference dialog. */
export const PREF_GROUPS: PrefGroup[] = [
  { field: 'travelStyles', label: 'Travel style', description: 'The feel you like in a trip.',
    options: list(['RELAXED', 'Relaxed'], ['ADVENTURE', 'Adventure'], ['FOODIE', 'Foodie'], ['CULTURE', 'Culture'], ['NATURE', 'Nature'], ['LUXURY', 'Luxury'], ['BUDGET', 'Budget'], ['NIGHTLIFE', 'Nightlife']) },
  { field: 'transportPreferences', label: 'Getting around', description: 'How you prefer to move.',
    options: list(['WALK', 'Walk'], ['BIKE', 'Bike or scooter'], ['AUTO', 'Auto rickshaw'], ['CAB', 'Cab'], ['PUBLIC_TRANSPORT', 'Public transport']) },
  { field: 'dietaryPreferences', label: 'Diet', description: 'What you eat.',
    options: list(['EVERYTHING', 'Everything'], ['VEGETARIAN', 'Vegetarian'], ['VEGAN', 'Vegan'], ['HALAL', 'Halal']) },
  { field: 'foodInterests', label: 'Food interests', description: 'Meals you go looking for.',
    options: list(['LOCAL', 'Local food'], ['STREET_FOOD', 'Street food'], ['FINE_DINING', 'Fine dining'], ['SEAFOOD', 'Seafood']) },
  { field: 'activityInterests', label: 'Activities', description: 'Things you like to do.',
    options: list(['BEACHES', 'Beaches'], ['NATURE', 'Nature'], ['HISTORY', 'History'], ['CULTURE', 'Culture'], ['ADVENTURE', 'Adventure'], ['NIGHTLIFE', 'Nightlife']) },
];

const readable = (id: string) => id.charAt(0) + id.slice(1).toLowerCase().replace(/_/g, ' ');

/** The group's choices, plus anything already chosen that isn't among them, so nothing saved is hidden. */
export function optionsFor(group: PrefGroup, chosen: readonly string[]): PrefOption[] {
  const extra = chosen.filter((id) => !group.options.some((o) => o.id === id));
  return [...group.options, ...extra.map((id) => ({ id, label: readable(id) }))];
}

export const toggled = (chosen: readonly string[], id: string): string[] =>
  chosen.includes(id) ? chosen.filter((x) => x !== id) : [...chosen, id];

/** The four levels the account stores; the amounts are the ones the preference dialog sorts into them. */
export const BUDGET_LEVELS = [
  { id: 'BUDGET', label: 'Budget', range: 'under ₹20,000 a trip' },
  { id: 'MODERATE', label: 'Moderate', range: '₹20,000 to ₹45,000 a trip' },
  { id: 'PREMIUM', label: 'Premium', range: '₹45,000 to ₹90,000 a trip' },
  { id: 'LUXURY', label: 'Luxury', range: '₹90,000 a trip or more' },
] as const;

/** The price line of a saved place, from the text saved with it. */
export function savedPrice(text?: string | null): string {
  const value = text?.trim();
  if (!value || value === '—') return 'Price not listed';
  const plain = /^₹?\s*(\d[\d,]*)$/.exec(value)?.[1];
  if (plain === undefined) return value;
  const amount = Number(plain.replace(/,/g, ''));
  return amount === 0 ? 'Free entry' : `Est. ₹${amount.toLocaleString('en-IN')}`;
}

export function savedCoords(pair?: readonly number[] | null): [number, number] | null {
  return Array.isArray(pair) && pair.length === 2 && pair.every((n) => typeof n === 'number' && Number.isFinite(n)) && (pair[0] !== 0 || pair[1] !== 0)
    ? [pair[0], pair[1]] : null;
}

/** The sentence "Test voice" speaks. With Auto there is no spoken language to copy, so English. */
export function voiceSample(language: 'auto' | 'hi' | 'en' | 'bn'): { text: string; code: string } {
  if (language === 'hi') return { text: 'नमस्ते। आपकी यात्रा के लिए मेरी आवाज़ ऐसी सुनाई देगी।', code: 'hi-IN' };
  if (language === 'bn') return { text: 'নমস্কার। আপনার ভ্রমণে আমার কণ্ঠস্বর এমন শোনাবে।', code: 'bn-IN' };
  return { text: 'Hello. This is how I will sound on your trips.', code: 'en-IN' };
}
