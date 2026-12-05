import React from 'react';
import { cleanAiMessageText } from '../../common/FormattedText';
import { parseBlocks, parseInline, type Inline, type ListItem } from './chatModel';

const inline = (parts: Inline[]): React.ReactNode => parts.map((p, i) => {
  if (p.type === 'text') return p.text;
  if (p.type === 'code') return <code key={i}>{p.text}</code>;
  if (p.type === 'strong') return <strong key={i}>{inline(p.children)}</strong>;
  if (p.type === 'em') return <em key={i}>{inline(p.children)}</em>;
  return <a key={i} href={p.href} target="_blank" rel="noopener noreferrer">{inline(p.children)}</a>;
});

const text = (source: string) => inline(parseInline(source));

/** Top-level items, each with the indented items under it. */
function List({ items }: { items: ListItem[] }) {
  const groups: { item: ListItem; sub: ListItem[] }[] = [];
  for (const item of items) {
    if (item.depth === 1 && groups.length) groups[groups.length - 1].sub.push(item);
    else groups.push({ item, sub: [] });
  }
  const ordered = groups[0]?.item.ordered;
  const Tag = ordered ? 'ol' : 'ul';
  return (
    <Tag start={ordered ? groups[0].item.number : undefined}>
      {groups.map(({ item, sub }, i) => (
        <li key={i}>
          {text(item.text)}
          {sub.length > 0 && <List items={sub.map((s) => ({ ...s, depth: 0 }))} />}
        </li>
      ))}
    </Tag>
  );
}

/** A reply's markdown as real headings, lists and links. */
export const Markdown: React.FC<{ content: unknown }> = ({ content }) => (
  <div className="d-md-chat">
    {parseBlocks(cleanAiMessageText(content)).map((b, i) => {
      if (b.type === 'heading') return <h3 key={i}>{text(b.text)}</h3>;
      if (b.type === 'code') return <pre key={i}><code>{b.text}</code></pre>;
      if (b.type === 'list') return <List key={i} items={b.items} />;
      return <p key={i}>{b.lines.map((line, n) => <React.Fragment key={n}>{n > 0 && <br />}{text(line)}</React.Fragment>)}</p>;
    })}
  </div>
);
