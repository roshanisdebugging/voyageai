/** Pure rules of the desktop Jarvis chat (GuideDesktop.tsx); tested by tests/guideChatModel.test.mjs. */

export type GuideMode = 'local' | 'trip';

export const MAX_CHARS = 1000;
/** The counter only appears from here on. */
export const COUNT_FROM = 900;

/** The stand-in greeting the page adds when there is no history: the desktop shows its empty state instead. */
export const WELCOME_ID = 'welcome';

export const isRealMessage = (m: { id?: string }) => m.id !== WELCOME_ID;

export function placeholderText(mode: GuideMode, locationName: string, tripName: string): string {
  if (mode === 'trip') return tripName ? `Ask about your ${tripName} trip` : 'Ask about your trip';
  return locationName ? `Ask about places near ${locationName}` : 'Ask about places near you';
}

export type SuggestionKind = 'food' | 'sights' | 'explore' | 'health' | 'plan' | 'travel' | 'pack';
export interface Suggestion { kind: SuggestionKind; ask: string }

/** Four openers per mode. Each is just a question: nothing here claims anything about a place. */
export function suggestions(mode: GuideMode, tripName: string): Suggestion[] {
  if (mode === 'trip') {
    const where = tripName || 'my destination';
    return [
      { kind: 'plan', ask: `What should I do on day 1 in ${where}?` },
      { kind: 'food', ask: `What food should I try in ${where}?` },
      { kind: 'travel', ask: `How do I get around ${where}?` },
      { kind: 'pack', ask: `What should I pack for ${where}?` },
    ];
  }
  return [
    { kind: 'food', ask: 'Where can I get good local food near me?' },
    { kind: 'sights', ask: 'What should I see near me today?' },
    { kind: 'explore', ask: 'Which places near me do most visitors miss?' },
    { kind: 'health', ask: 'Where is the nearest pharmacy?' },
  ];
}

/** The line beside a failed answer: where the question is now. */
export function failedLine(question: string, composer: string): string {
  if (!question) return "Jarvis couldn't answer.";
  return composer.trim() === question ? "Jarvis couldn't answer. Your question is still in the box." : `Jarvis couldn't answer “${question}”.`;
}

export type OpenState = { text: string; tone: 'open' | 'closed' | 'unknown' };

export function openState(open: boolean | null | undefined): OpenState {
  if (open === true) return { text: 'Open now', tone: 'open' };
  if (open === false) return { text: 'Closed', tone: 'closed' };
  return { text: 'Hours not available', tone: 'unknown' };
}

/** What to say about a long message; null while there is plenty of room. */
export function lengthNote(length: number): { text: string; over: boolean } | null {
  if (length > MAX_CHARS) {
    const n = length - MAX_CHARS;
    return { text: `${n} ${n === 1 ? 'character' : 'characters'} over the free plan’s 1,000 limit. Shorten your message to send it.`, over: true };
  }
  return length >= COUNT_FROM ? { text: `${MAX_CHARS - length} characters left`, over: false } : null;
}

export const isRetryChip = (chip: string) => /^retry/i.test(chip);

// ── Markdown: the small part of it that chat replies use ──

export type Inline =
  | { type: 'text'; text: string }
  | { type: 'code'; text: string }
  | { type: 'strong'; children: Inline[] }
  | { type: 'em'; children: Inline[] }
  | { type: 'link'; href: string; children: Inline[] };

export interface ListItem { depth: 0 | 1; ordered: boolean; number?: number; text: string }

export type Block =
  | { type: 'heading'; text: string }
  | { type: 'paragraph'; lines: string[] }
  | { type: 'list'; items: ListItem[] }
  | { type: 'code'; text: string };

const LIST_LINE = /^(\s*)(?:(\d{1,3})[.)]|[-*•])\s+(.*)$/;
const HEADING_LINE = /^\s{0,3}#{1,6}\s+(.*)$/;

export function parseBlocks(source: string): Block[] {
  const blocks: Block[] = [];
  const lines = source.replace(/\r\n?/g, '\n').split('\n');
  let open: Block | null = null;
  const close = () => { open = null; };
  for (let i = 0; i < lines.length; i++) {
    const line = lines[i];
    if (/^\s*```/.test(line)) {
      const code: string[] = [];
      for (i++; i < lines.length && !/^\s*```/.test(lines[i]); i++) code.push(lines[i]);
      blocks.push({ type: 'code', text: code.join('\n') });
      close();
      continue;
    }
    if (!line.trim()) { // a blank line ends a paragraph; a list carries on if more items follow
      if ((open as Block | null)?.type === 'paragraph') close();
      continue;
    }
    const heading = HEADING_LINE.exec(line);
    if (heading) {
      blocks.push({ type: 'heading', text: heading[1].replace(/\s+#+\s*$/, '') });
      close();
      continue;
    }
    const item = LIST_LINE.exec(line);
    if (item) {
      const entry: ListItem = {
        depth: item[1].length >= 2 ? 1 : 0, ordered: item[2] !== undefined,
        ...(item[2] !== undefined ? { number: Number(item[2]) } : {}), text: item[3],
      };
      const current = open as Block | null;
      if (current?.type === 'list') current.items.push(entry);
      else { open = { type: 'list', items: [entry] }; blocks.push(open); }
      continue;
    }
    const current = open as Block | null;
    if (current?.type === 'list' && /^\s{2,}/.test(line)) { // an item's wrapped line
      current.items[current.items.length - 1].text += ` ${line.trim()}`;
    } else if (current?.type === 'paragraph') {
      current.lines.push(line.trim());
    } else {
      open = { type: 'paragraph', lines: [line.trim()] };
      blocks.push(open);
    }
  }
  return blocks;
}

/** Only addresses that are safe to open; anything else stays plain text. */
export const safeHref = (url: string) => (/^(https?:\/\/|tel:|mailto:)/i.test(url) ? url : null);

const INLINE = /(`[^`]+`)|\[([^\]]+)\]\(([^()\s]+(?:\([^()\s]*\))?[^()\s]*)\)|\*\*(.+?)\*\*|\*([^*\s](?:[^*]*[^*\s])?)\*|(https?:\/\/[^\s<>()]*[^\s<>().,;:!?'"*])/;

export function parseInline(text: string): Inline[] {
  const out: Inline[] = [];
  let rest = text;
  while (rest) {
    const m = INLINE.exec(rest);
    if (!m) break;
    if (m.index > 0) out.push({ type: 'text', text: rest.slice(0, m.index) });
    if (m[1]) out.push({ type: 'code', text: m[1].slice(1, -1) });
    else if (m[2] !== undefined) {
      const href = safeHref(m[3]);
      if (href) out.push({ type: 'link', href, children: parseInline(m[2]) });
      else out.push(...parseInline(m[2]));
    } else if (m[4] !== undefined) out.push({ type: 'strong', children: parseInline(m[4]) });
    else if (m[5] !== undefined) out.push({ type: 'em', children: parseInline(m[5]) });
    else out.push({ type: 'link', href: m[6], children: [{ type: 'text', text: m[6] }] });
    rest = rest.slice(m.index + m[0].length);
  }
  if (rest) out.push({ type: 'text', text: rest });
  return out;
}

const inlineText = (parts: Inline[]): string => parts.map((p) => {
  if (p.type === 'text' || p.type === 'code') return p.text;
  const inner = inlineText(p.children);
  return p.type === 'link' && p.href !== inner ? `${inner} (${p.href})` : inner;
}).join('');

/** What "Copy" puts on the clipboard: the reply without markdown marks. */
export function plainText(source: string): string {
  return parseBlocks(source).map((b) => {
    if (b.type === 'code') return b.text;
    if (b.type === 'heading') return inlineText(parseInline(b.text));
    if (b.type === 'paragraph') return b.lines.map((l) => inlineText(parseInline(l))).join('\n');
    return b.items.map((i) => `${i.depth ? '  ' : ''}${i.ordered ? `${i.number}.` : '-'} ${inlineText(parseInline(i.text))}`).join('\n');
  }).join('\n\n');
}
