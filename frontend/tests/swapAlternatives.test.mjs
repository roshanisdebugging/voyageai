// Alternatives / swap formatting + the live budget bar numbers (src/features/itinerary/swapLogic.ts). Run: npm test
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { loadTs } from './tsload.mjs';

const here = dirname(fileURLToPath(import.meta.url));
const L = await loadTs(join(here, '..', 'src', 'features', 'itinerary', 'swapLogic.ts'));

let failed = 0, total = 0;
const check = (name, ok, detail = '') => { total++; if (!ok) failed++; console.log(`${ok ? 'PASS' : 'FAIL'} ${name}${detail !== '' ? `  [${detail}]` : ''}`); };

let b = L.budgetBar(25000, 8600, 0, 7000);
check('bar: committed = stay + travel + activities, left = budget - committed', b.committed === 15600 && b.left === 9400 && !b.over && b.pct === 62, JSON.stringify(b));
check('bar label "Committed ₹15,600 of ₹25,000 · ₹9,400 left"', b.label === 'Committed ₹15,600 of ₹25,000 · ₹9,400 left', b.label);
const after = L.budgetBar(25000, 8600 - 600 + 1800, 0, 7000);
check('a swap moves the bar by exactly cost(new) - cost(old)', after.committed - b.committed === 1200 && after.left === 8200);
b = L.budgetBar(10000, 9000, 2000, 0);
check('over budget: over flag, "₹1,000 over", bar capped at 100', b.over && b.pct === 100 && b.label.endsWith('₹1,000 over'), b.label);
b = L.budgetBar(null, 500, 0, 0);
check('no budget: no bar, says so', !b.hasBudget && b.label.includes('no budget set'));
check('deltaText: +, -, same', L.deltaText(900) === '+₹900' && L.deltaText(-440) === '−₹440' && L.deltaText(0) === 'same cost');
check('headroom note: "₹900 left — pricier options need ₹300 more room"',
  L.headroomNote({ headroom_inr: 900, headroom_limited: true, upgrade_gap_inr: 300 }) === '₹900 left — pricier options need ₹300 more room');
check('no note when not limited', L.headroomNote({ headroom_inr: 900, headroom_limited: false, upgrade_gap_inr: null }) === null);
const r = { plan_diff: { changed: [{ slotId: 'a', before: { name: 'Fort Aguada', cost: 600 }, after: { name: 'Heritage Spa', cost: 1800 } }], moved: [{ slotId: 'b', title: 'x', from: '05:00 PM', to: '05:20 PM' }] }, totals: {}, warnings: [], can_undo: true };
check('change strip text names both places, the cost change and moved stops', L.changeSummary(r) === 'Fort Aguada → Heritage Spa (+₹1,200) · 1 later stop moved', L.changeSummary(r));
check('undo strip text', L.changeSummary({ ...r, plan_diff: { changed: [], moved: [], restored: 'Fort → Spa' } }) === 'Restored: Fort → Spa');
check('remove strip: names the stop, the money back, a free day', L.changeSummary({ plan_diff: { changed: [], moved: [], removed: [{ slotId: 'a', name: 'Fort Aguada', cost: 600 }], dayEmpty: true }, totals: {}, warnings: [], can_undo: true }) === 'Removed Fort Aguada · ₹600 back in your budget · this day is now free', L.changeSummary({ plan_diff: { changed: [], moved: [], removed: [{ slotId: 'a', name: 'Fort Aguada', cost: 600 }], dayEmpty: true }, totals: {}, warnings: [], can_undo: true }));
check('remove strip: a stop with no known cost promises no money', L.changeSummary({ plan_diff: { changed: [], moved: [], removed: [{ slotId: 'a', name: 'Beach', cost: null }] }, totals: {}, warnings: [], can_undo: true }) === 'Removed Beach');
check('undo of a removal reads "Brought back"', L.changeSummary({ ...r, plan_diff: { changed: [], moved: [], restored: 'Removed Fort Aguada' } }) === 'Brought back Fort Aguada');

console.log(`${total - failed}/${total} passed`);
process.exit(failed ? 1 : 0);
