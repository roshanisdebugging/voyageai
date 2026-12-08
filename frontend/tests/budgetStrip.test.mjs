// The itinerary page's budget strip (src/components/itinerary/budgetStrip.ts). Run from frontend/: npm test
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { loadTs } from './tsload.mjs';

const here = dirname(fileURLToPath(import.meta.url));
const B = await loadTs(join(here, '..', 'src', 'components', 'itinerary', 'budgetStrip.ts'));

let failed = 0, total = 0;
const check = (name, ok, detail = '') => { total++; if (!ok) failed++; console.log(`${ok ? 'PASS' : 'FAIL'} ${name}${detail !== '' ? `  [${detail}]` : ''}`); };

const itin = { days: [{ activities: [{ estimatedCostInr: 500 }, { estimatedCostInr: null }, {}] }, { activities: [{ estimatedCostInr: 1200 }] }] };
check('planned = only the known activity costs', B.plannedCost(itin) === 1700, B.plannedCost(itin));
check('no known cost -> planned unknown (not 0)', B.plannedCost({ days: [{ activities: [{}] }] }) === null && B.plannedCost(null) === null);
check('spent = the saved expenses', B.spentTotal([{ amount: 300 }, { amount: 2900 }, { amount: null }]) === 3200);

let m = B.budgetStripModel(25000, 18400, 3200);
check('label "Budget ₹25,000 · Planned ₹18,400 · Spent ₹3,200"', m.label === 'Budget ₹25,000 · Planned ₹18,400 · Spent ₹3,200', m.label);
check('bar: spent 13%, planned 74%', m.spentPct === 13 && m.plannedPct === 74 && !m.overBudget, `${m.spentPct}/${m.plannedPct}`);
m = B.budgetStripModel(25000, null, 0);
check('planned unknown -> left out of the label', m.label === 'Budget ₹25,000 · Spent ₹0', m.label);
m = B.budgetStripModel(10000, 14000, 2000);
check('planned over the budget -> over budget, bar capped at 100', m.overBudget && m.plannedPct === 100);
m = B.budgetStripModel(null, 1200, 300);
check('no budget -> "No budget set", no bar values', !m.hasBudget && m.label.startsWith('No budget set') && m.spentPct === 0 && !m.overBudget, m.label);
check('budget 0 counts as none', !B.budgetStripModel(0, null, 0).hasBudget);

check('"25,000" -> 25000', B.parseBudgetInput('25,000').amount === 25000);
check('"₹ 40000" -> 40000', B.parseBudgetInput('₹ 40000').amount === 40000);
check('empty -> asks for rupees', B.parseBudgetInput('').amount === null && /rupees/.test(B.parseBudgetInput('').error));
check('500 -> refused with the range (same as the server)', B.parseBudgetInput('500').amount === null
  && B.parseBudgetInput('500').error === 'Budget must be between ₹1,000 and ₹1,00,00,000.', B.parseBudgetInput('500').error);
check('abc -> refused', B.parseBudgetInput('abc').amount === null);
check('range matches the server (1,000 .. 1,00,00,000)', B.MIN_BUDGET_INR === 1000 && B.MAX_BUDGET_INR === 10_000_000);

// strict budget: travel counts, the generation's fit note
check('travel: cheapest recommended, there and back', B.transportBudgetCost([
  { status: 'RECOMMENDED', estimatedFare: 1500 }, { status: 'RECOMMENDED', estimatedFare: 900 }]) === 1800);
check('travel: what the user chose replaces the estimate (cancelled ignored)', B.transportBudgetCost([
  { status: 'RECOMMENDED', estimatedFare: 900 }, { status: 'SELECTED', transportType: 'TRAIN', estimatedFare: 2500 },
  { status: 'CANCELLED', estimatedFare: 9000 }]) === 2500);
check('travel: none -> 0', B.transportBudgetCost([]) === 0 && B.transportBudgetCost(null) === 0);
check('travel: a local cab the user adds is on top of the train round trip, not instead of it', B.transportBudgetCost([
  { status: 'RECOMMENDED', transportType: 'TRAIN', estimatedFare: 4000 },
  { status: 'SELECTED', transportType: 'CAB', pickupLocation: 'Hotel', dropoffLocation: 'Amber Fort', estimatedFare: 300 }]) === 8300);
const places = B.tripPlaces({ origin: { name: 'Kolkata' }, destination: { name: 'Bengaluru' }, baseArea: { name: 'Whitefield, Bengaluru' } });
const eventLegs = [
  { status: 'RECOMMENDED', transportType: 'FLIGHT', pickupLocation: 'Kolkata (CCU)', dropoffLocation: 'Bengaluru (BLR)', estimatedFare: 6000 },
  { status: 'RECOMMENDED', transportType: 'CAB', pickupLocation: 'Kempegowda Airport, Bengaluru', dropoffLocation: 'Whitefield', estimatedFare: 700 }];
check('travel: an event trip\'s airport cab is not taken as the trip\'s travel (same as the server)',
  B.transportBudgetCost(eventLegs, places) === 12000 && B.transportBudgetCost(eventLegs.slice(1), places) === 1400,
  B.transportBudgetCost(eventLegs, places));
check('plan total = activities + travel', B.planTotal(3000, 1800) === 4800 && B.planTotal(null, 1800) === 1800
  && B.planTotal(null, 0) === null);
m = B.budgetStripModel(25000, 20000, 0, 1800);
check('label shows the travel part', m.label === 'Budget ₹25,000 · Planned ₹20,000 (incl. travel ₹1,800) · Spent ₹0', m.label);
check('fit note: trimmed', B.autoFitNote({ removed: 3, saved: 4200, fits: true }, 20000)
  === 'Trimmed 3 paid stops (₹4,200) to fit your ₹20,000 budget.');
check('fit note: still over says why', /Still ₹2,000 over: travel there and back alone costs ₹9,000/.test(
  B.autoFitNote({ removed: 0, fits: false, over: 2000, travel: 9000 }, 7000) || ''));
check('fit note: still over for another reason doesn\'t blame travel',
  B.autoFitNote({ removed: 2, fits: false, over: 1200, travel: 0 }, 5000) === 'Still ₹1,200 over after trimming. Raise the budget or remove more stops.',
  B.autoFitNote({ removed: 2, fits: false, over: 1200, travel: 0 }, 5000));
// ramp-up: room after the stay / meals reserve
check('dining planned = DINING costs only', B.diningPlanned({ days: [{ activities: [
  { activityType: 'DINING', estimatedCostInr: 800 }, { activityType: 'SIGHTSEEING', estimatedCostInr: 500 },
  { activityType: 'dining', estimatedCostInr: 200 }, { activityType: 'DINING', estimatedCostInr: null }] }] }) === 1000);
check('reserve = stays + meals not already planned (same rule as the server)',
  B.rampReserve({ stays: 7000, meals: 5400 }, 2000) === 10400 && B.rampReserve({ stays: 7000, meals: 5400 }, 99999) === 7000
  && B.rampReserve(null, 0) === 0);
check('spare for ramp-up = budget - reserve - plan, never below 0',
  B.spareForRamp(14700, 9700, 3000) === 2000 && B.spareForRamp(5000, 9700, 3000) === 0 && B.spareForRamp(0, 0, 0) === 0);
check('fit note: nothing trimmed -> none', B.autoFitNote({ removed: 0, fits: true }, 1000) === null && B.autoFitNote(null, 1) === null);

console.log(`\n${total - failed}/${total} passed`);
process.exit(failed ? 1 : 0);
