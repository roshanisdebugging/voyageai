// Budget AI dialog logic (src/components/itinerary/budgetRebalance.ts). Run from frontend/: npm test
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { loadTs } from './tsload.mjs';

const here = dirname(fileURLToPath(import.meta.url));
const R = await loadTs(join(here, '..', 'src', 'components', 'itinerary', 'budgetRebalance.ts'));

let failed = 0, total = 0;
const check = (name, ok, detail = '') => { total++; if (!ok) failed++; console.log(`${ok ? 'PASS' : 'FAIL'} ${name}${detail !== '' ? `  [${detail}]` : ''}`); };

const ch = (id, dayNumber, delta, recommended, kind = 'REPLACE') => ({
  id, kind, activityId: `a-${id}`, dayNumber, date: `2027-01-${10 + dayNumber}`, timeSlot: '10:00',
  before: { title: 'Old', cost: 1000 }, after: kind === 'REMOVE' ? null : { title: 'New', cost: 1000 + delta, verifyStatus: 'verified' },
  delta, reason: '', recommended,
});

// CUT: plan 30000, budget 25000
const cut = { plannedBefore: 30000, newBudget: 25000, changes: [ch('c1', 2, -3000, true), ch('c2', 1, -2500, true, 'REMOVE'), ch('c3', 1, -800, false)] };
check('default selection = the recommended changes', [...R.defaultSelection(cut)].sort().join() === 'c1,c2');
let t = R.selectionTotals(cut, R.defaultSelection(cut));
check('CUT: both ticked -> 24,500, within budget', t.plannedAfter === 24500 && t.delta === -5500 && t.withinBudget && t.overBy === 0, JSON.stringify(t));
t = R.selectionTotals(cut, new Set(['c1']));
check('CUT: one ticked -> still over by 2,000', t.plannedAfter === 27000 && !t.withinBudget && t.overBy === 2000, JSON.stringify(t));
t = R.selectionTotals(cut, new Set());
check('nothing ticked -> unchanged plan', t.plannedAfter === 30000 && t.delta === 0 && t.overBy === 5000, JSON.stringify(t));
t = R.selectionTotals(cut, new Set(['c1', 'c2', 'c3']));
check('an extra alternative ticked saves more', t.plannedAfter === 23700, t.plannedAfter);

// UPGRADE: plan 20000, budget 26000
const up = { plannedBefore: 20000, newBudget: 26000, changes: [ch('u1', 1, 3000, true), ch('u2', 2, 2500, true), ch('u3', 2, 4000, false)] };
t = R.selectionTotals(up, R.defaultSelection(up));
check('UPGRADE: recommended -> 25,500, within budget', t.plannedAfter === 25500 && t.withinBudget, JSON.stringify(t));
t = R.selectionTotals(up, new Set(['u1', 'u2', 'u3']));
check('UPGRADE: ticking the extra goes over by 3,500', !t.withinBudget && t.overBy === 3500, JSON.stringify(t));
check('exactly on the budget counts as within', R.selectionTotals({ plannedBefore: 100, newBudget: 100, changes: [] }, new Set()).withinBudget);
check('unknown ticked ids are ignored', R.selectionTotals(cut, new Set(['zzz'])).delta === 0);
check('no changes -> empty selection', R.defaultSelection({ changes: [] }).size === 0);

const groups = R.groupByDay([ch('x', 2, -1, true), ch('y', 1, -1, true), ch('z', 2, -1, false)]);
check('grouped by day, days in order', groups.map((g) => g.dayNumber).join() === '1,2', groups.map((g) => g.dayNumber).join());
check('a day keeps the server order', groups[1].changes.map((c) => c.id).join() === 'x,z');
check('no changes -> no groups', R.groupByDay([]).length === 0);

check('presets: -20/-10/+10/+25 to the nearest 500', R.presetAmounts(20000).join() === '16000,18000,22000,25000', R.presetAmounts(20000).join());
check('presets round to 500', R.presetAmounts(12345).every((v) => v % 500 === 0), R.presetAmounts(12345).join());
check('presets stay inside the allowed range', R.presetAmounts(1200).every((v) => v >= 1000) && R.presetAmounts(9_900_000).every((v) => v <= 10_000_000), R.presetAmounts(1200).join());
check('presets never repeat the current budget', !R.presetAmounts(1000).includes(1000) && new Set(R.presetAmounts(1000)).size === R.presetAmounts(1000).length, R.presetAmounts(1000).join());
check('no usable current budget -> no presets', R.presetAmounts(0).length === 0 && R.presetAmounts(NaN).length === 0);

console.log(`\n${total - failed}/${total} passed`);
process.exit(failed ? 1 : 0);
