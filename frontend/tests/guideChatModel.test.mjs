// The desktop Jarvis chat: placeholders, openers, open status, length note and the small markdown reader.
import assert from 'node:assert/strict';
import { fileURLToPath } from 'node:url';
import { loadTs } from './tsload.mjs';

const m = await loadTs(fileURLToPath(new URL('../src/components/tour-guide/desktop/chatModel.ts', import.meta.url)));

assert.equal(m.placeholderText('local', 'Lohana South', 'Goa'), 'Ask about places near Lohana South');
assert.equal(m.placeholderText('local', '', 'Goa'), 'Ask about places near you');
assert.equal(m.placeholderText('trip', 'Lohana South', 'Goa'), 'Ask about your Goa trip');
assert.equal(m.placeholderText('trip', '', ''), 'Ask about your trip');

assert.equal(m.suggestions('local', 'Goa').length, 4);
assert.equal(m.suggestions('trip', 'Goa').length, 4);
assert.ok(m.suggestions('trip', 'Goa').every((s) => s.ask.includes('Goa')));
assert.equal(m.failedLine('Hi', 'Hi'), "Jarvis couldn't answer. Your question is still in the box.");
assert.equal(m.failedLine('Hi', ''), "Jarvis couldn't answer “Hi”.");
assert.equal(m.failedLine('', ''), "Jarvis couldn't answer.");
assert.equal(m.isRealMessage({ id: 'welcome' }), false);
assert.equal(m.isRealMessage({ id: 'u_1' }), true);

assert.deepEqual(m.openState(true), { text: 'Open now', tone: 'open' });
assert.deepEqual(m.openState(false), { text: 'Closed', tone: 'closed' });
assert.deepEqual(m.openState(null), { text: 'Hours not available', tone: 'unknown' });

assert.equal(m.lengthNote(10), null);
assert.deepEqual(m.lengthNote(950), { text: '50 characters left', over: false });
assert.deepEqual(m.lengthNote(1000), { text: '0 characters left', over: false });
assert.equal(m.lengthNote(1001).over, true);
assert.match(m.lengthNote(1001).text, /^1 character over/);

const blocks = m.parseBlocks('Intro line\nsecond line\n\n### Morning\n1. First\n2. Second\n   wrapped\n  - sub\n\n- loose\n\n```\ncode here\n```');
assert.deepEqual(blocks.map((b) => b.type), ['paragraph', 'heading', 'list', 'code']);
assert.deepEqual(blocks[0].lines, ['Intro line', 'second line']);
assert.equal(blocks[1].text, 'Morning');
assert.deepEqual(blocks[2].items.map((i) => [i.depth, i.ordered, i.text]), [[0, true, 'First'], [0, true, 'Second wrapped'], [1, false, 'sub'], [0, false, 'loose']]);
assert.equal(blocks[3].text, 'code here');
assert.equal(m.parseBlocks('3) Third')[0].items[0].number, 3);

const parts = m.parseInline('See **bold [site](https://a.in/x)** and *soft* `x*y` at https://b.in/page.');
assert.deepEqual(parts.map((p) => p.type), ['text', 'strong', 'text', 'em', 'text', 'code', 'text', 'link', 'text']);
assert.equal(parts[1].children[1].href, 'https://a.in/x');
assert.equal(parts[7].href, 'https://b.in/page');
// An unsafe address never becomes a link; its words stay.
assert.deepEqual(m.parseInline('[click](javascript:alert)'), [{ type: 'text', text: 'click' }]);
assert.equal(m.safeHref('data:text/html,x'), null);
assert.equal(m.safeHref('tel:112'), 'tel:112');
// A lone star (2 * 3) is not emphasis.
assert.deepEqual(m.parseInline('2 * 3 * 4'), [{ type: 'text', text: '2 * 3 * 4' }]);

assert.equal(m.plainText('### Plan\n\n1. **Fort** at [site](https://a.in)\n- tip\n\nBye *now*'), 'Plan\n\n1. Fort at site (https://a.in)\n- tip\n\nBye now');
console.log('guideChatModel: all passed');
