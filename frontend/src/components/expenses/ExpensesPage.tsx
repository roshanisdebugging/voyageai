import React, { useState, useRef } from 'react';
import { Portal } from '../common/Portal';
import { useNavigate } from 'react-router-dom';
import { useApp } from '../../context/AppContext';
import { useTrip } from '../../features/trip/TripContext';
import {
  Wallet, ArrowLeft, Plus, PieChart, Sparkles, Car, Building2, UtensilsCrossed, ShoppingBag, Compass, CreditCard, X
} from 'lucide-react';
import type { Expense } from '../../types';
import { useDialogKeys } from '../../hooks/useDialogKeys';

// Theme variables only. On desktop `d-card` gives the itinerary's card surface, corners and shadow.
const CARD = 'd-card rounded-2xl border border-[var(--color-border)] bg-[var(--color-surface)] shadow-xs lg:border-0';
const FOCUS = 'focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[var(--color-primary)]';
const ACCENT = 'bg-[var(--itinerary-accent-surface)] text-[var(--itinerary-accent)]';
const PRIMARY = 'bg-[var(--color-primary)] text-white dark:text-zinc-950 hover:brightness-90';
const FIELD = 'w-full rounded-2xl border border-[var(--color-border)] bg-[var(--color-surface-elevated)] px-3.5 py-3 text-xs text-[var(--color-text-primary)] outline-none placeholder:text-[var(--color-text-secondary)] focus:border-[var(--color-primary)]';
const LABEL = 'text-xs font-bold text-[var(--color-text-secondary)]';

export const ExpensesPage: React.FC = () => {
  const navigate = useNavigate();
  const { activeTrip, setTripView, setActiveTab, openAiAssistant } = useApp();
  const { currentTrip, expenses: tripExpenses, addExpense: addTripExpense } = useTrip();

  const activeDestName = (currentTrip?.destination?.name) || (typeof activeTrip?.destination === 'string' ? activeTrip.destination : '') || 'your trip';

  const [showAddModal, setShowAddModal] = useState(false);
  const [title, setTitle] = useState('');
  const [amount, setAmount] = useState('');
  const [category, setCategory] = useState<Expense['category']>('Food');
  const [isSplit, setIsSplit] = useState(true);

  const [saveError, setSaveError] = useState<string | null>(null);
  const dialogRef = useRef<HTMLDivElement>(null);
  useDialogKeys(showAddModal, () => setShowAddModal(false), dialogRef);

  // Only the trip's saved expenses, with their real date (no local copies, so nothing is counted twice).
  const combinedExpenses: Expense[] = tripExpenses.map(e => ({
    id: e.id,
    title: e.title,
    amount: e.amount,
    category: e.category,
    date: e.createdAt ? new Date(e.createdAt).toLocaleDateString('en-IN', { day: 'numeric', month: 'short' }) : '',
    paidBy: e.paidBy || 'Me',
    isSplit: e.isSplit,
  }));

  const totalSpent = combinedExpenses.reduce((acc, e) => acc + e.amount, 0);
  // The trip's real budget amount; 0 when the trip has none.
  const targetBudget = currentTrip?.budget?.targetAmount ?? 0;
  const budgetRemaining = Math.max(0, targetBudget - totalSpent);
  const progressPct = targetBudget > 0 ? Math.min(100, Math.round((totalSpent / targetBudget) * 100)) : 0;

  // Category totals breakdown
  const categoryTotals: Record<string, number> = {
    Food: 0,
    Transport: 0,
    Hotel: 0,
    Activities: 0,
    Shopping: 0,
    Other: 0
  };

  combinedExpenses.forEach(exp => {
    categoryTotals[exp.category] = (categoryTotals[exp.category] || 0) + exp.amount;
  });

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!title || !amount) return;
    const numAmount = Number(amount);

    setSaveError(null);
    try {
      await addTripExpense({
        title,
        amount: numAmount,
        category,
        paidBy: 'Me',
        isSplit,
      });
    } catch (err) {
      // Not saved: say so and keep the form open. Never show it as if it were saved.
      setSaveError((err as Error)?.message || 'Could not save the expense. Please try again.');
      return;
    }

    setTitle('');
    setAmount('');
    setShowAddModal(false);
  };

  const getCatIcon = (cat: string) => {
    switch (cat) {
      case 'Transport': return <Car className="w-4 h-4" />;
      case 'Hotel': return <Building2 className="w-4 h-4" />;
      case 'Food': return <UtensilsCrossed className="w-4 h-4" />;
      case 'Shopping': return <ShoppingBag className="w-4 h-4" />;
      case 'Activities': return <Compass className="w-4 h-4" />;
      default: return <CreditCard className="w-4 h-4" />;
    }
  };

  return (
    <div className="space-y-6 pb-28 max-w-xl mx-auto animate-fadeIn">
      {/* Header Bar */}
      <div className="flex flex-wrap items-center justify-between gap-2 pt-1">
        <button
          type="button"
          onClick={() => {
            setTripView('home');
            setActiveTab('trips');
            navigate('/');
          }}
          className={`px-3 py-1.5 rounded-xl bg-[var(--color-surface)] hover:bg-[var(--color-surface-elevated)] text-[var(--color-primary)] text-xs font-black flex items-center gap-1.5 border border-[var(--color-border)] transition-all press-scale ${FOCUS}`}
        >
          <ArrowLeft className="w-4 h-4" />
          <span>Back to Trip</span>
        </button>

        <div className="flex items-center gap-1.5 px-3 py-1 rounded-full bg-[var(--color-surface-elevated)] text-[var(--color-primary)] border border-[var(--color-border)] text-xs font-bold">
          <Wallet className="w-3.5 h-3.5" />
          <span>{activeDestName} Expenses</span>
        </div>
      </div>

      {/* Hero Financial Overview */}
      <div className={`${CARD} p-6 space-y-5`}>
        <div className="flex flex-wrap items-end justify-between gap-3">
          <div>
            <span className="text-[11px] font-bold uppercase tracking-wider text-[var(--color-text-secondary)]">Total Spent</span>
            <div className="mt-1 text-3xl font-extrabold tabular-nums text-[var(--color-text-primary)]">₹{totalSpent.toLocaleString()}</div>
          </div>

          <div className="text-right">
            <span className="text-[11px] font-bold uppercase tracking-wider text-[var(--color-text-secondary)]">Remaining Budget</span>
            <div className={`mt-1 text-xl font-extrabold tabular-nums ${
              targetBudget <= 0 ? 'text-[var(--color-text-secondary)]' : budgetRemaining < 5000 ? 'text-[var(--color-warning)]' : 'text-[var(--color-primary)]'
            }`}>
              {targetBudget > 0 ? `₹${budgetRemaining.toLocaleString()}` : '—'}
            </div>
          </div>
        </div>

        {/* Budget Progress Meter */}
        <div className="space-y-2">
          <div className="flex flex-wrap items-center justify-between gap-2 text-xs font-bold">
            <span className="text-[var(--color-text-secondary)]">Budget Spent ({progressPct}%)</span>
            <span className="text-[var(--color-primary)] tabular-nums">{targetBudget > 0 ? `Target: ₹${targetBudget.toLocaleString()}` : 'No budget set'}</span>
          </div>
          <div className="h-3 w-full overflow-hidden rounded-full bg-[var(--color-surface-elevated)]">
            <div
              className={`h-full rounded-full transition-all duration-500 ${
                progressPct > 90 ? 'bg-[var(--color-danger)]' : progressPct > 75 ? 'bg-[var(--color-warning)]' : 'bg-[var(--color-primary)]'
              }`}
              style={{ width: `${progressPct}%` }}
            />
          </div>
        </div>

        {/* Action Button: Log New Expense */}
        <div className="flex gap-2">
          <button
            type="button"
            onClick={() => setShowAddModal(true)}
            className={`flex-1 py-3.5 rounded-2xl font-extrabold text-sm shadow-xs transition-all flex items-center justify-center gap-2 press-scale min-h-[50px] ${PRIMARY} ${FOCUS}`}
          >
            <Plus className="w-5 h-5" />
            <span>Add Expense</span>
          </button>

          <button
            type="button"
            onClick={() => openAiAssistant(`Analyze my current ${activeDestName} trip expenses of ₹${totalSpent} and suggest money-saving tips.`)}
            className={`px-4 py-3.5 rounded-2xl font-bold text-xs flex items-center gap-1.5 transition-all min-h-[50px] hover:brightness-95 dark:hover:brightness-125 ${ACCENT} ${FOCUS}`}
          >
            <Sparkles className="w-4 h-4" />
            <span>AI Budget Advice</span>
          </button>
        </div>
      </div>

      {/* Category Breakdown */}
      <div className="space-y-3">
        <h2 className="text-xs font-bold uppercase tracking-wider text-[var(--color-text-secondary)] flex items-center gap-1.5">
          <PieChart className="w-4 h-4 text-[var(--color-primary)]" />
          Category Expense Breakdown
        </h2>

        <div className="grid grid-cols-2 gap-2.5">
          {Object.entries(categoryTotals).map(([cat, val]) => (
            <div key={cat} className={`${CARD} p-3.5 space-y-2.5`}>
              <div className="flex items-center justify-between gap-2 text-xs">
                <span className="flex min-w-0 items-center gap-2 font-bold text-[var(--color-text-primary)]">
                  <span className={`flex size-7 shrink-0 items-center justify-center rounded-lg ${ACCENT}`}>{getCatIcon(cat)}</span>
                  <span className="truncate">{cat}</span>
                </span>
                <span className="font-extrabold tabular-nums text-[var(--color-text-primary)]">₹{val.toLocaleString()}</span>
              </div>
              <div className="h-1.5 w-full overflow-hidden rounded-full bg-[var(--color-surface-elevated)]">
                <div
                  className="h-full rounded-full bg-[var(--color-primary)]"
                  style={{ width: `${totalSpent > 0 ? Math.min(100, Math.round((val / totalSpent) * 100)) : 0}%` }}
                />
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Detailed Expense History List */}
      <div className="space-y-3 pt-2">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h2 className="text-sm font-black uppercase tracking-wider text-[var(--color-text-primary)]">
            Trip Expense History ({combinedExpenses.length})
          </h2>
          <span className="text-xs text-[var(--color-text-secondary)]">Sorted by Latest</span>
        </div>

        <div className="space-y-2">
          {combinedExpenses.map((exp) => (
            <div key={exp.id} className={`${CARD} p-3.5 flex items-center justify-between gap-3`}>
              <div className="flex items-center gap-3 min-w-0">
                <div className={`w-10 h-10 rounded-xl flex items-center justify-center shrink-0 ${ACCENT}`}>
                  {getCatIcon(exp.category)}
                </div>

                <div className="min-w-0">
                  <h4 className="font-extrabold text-sm text-[var(--color-text-primary)] truncate">{exp.title}</h4>
                  <div className="text-xs text-[var(--color-text-secondary)] flex items-center gap-1.5 mt-0.5">
                    <span>{exp.paidBy}</span>
                    {exp.date && (
                      <>
                        <span>·</span>
                        <span>{exp.date}</span>
                      </>
                    )}
                    {exp.isSplit && (
                      <span className={`px-1.5 py-0.5 rounded text-[10px] font-bold ${ACCENT}`}>
                        Split
                      </span>
                    )}
                  </div>
                </div>
              </div>

              <span className="text-base font-black tabular-nums text-[var(--color-text-primary)] text-right shrink-0">
                ₹{exp.amount.toLocaleString()}
              </span>
            </div>
          ))}
        </div>
      </div>

      {/* Log Expense Modal Overlay */}
      {showAddModal && (
        <Portal>
          <div ref={dialogRef} className="fixed inset-0 z-[var(--z-modal)] flex items-end-safe sm:items-center-safe justify-center bg-black/50 backdrop-blur-xs p-4 animate-fadeIn overflow-y-auto pb-[max(1rem,env(safe-area-inset-bottom))]">
          <form
            onSubmit={handleCreate}
            className="w-full max-w-md bg-[var(--color-surface)] border border-[var(--color-border)] rounded-3xl p-6 space-y-4 shadow-xl animate-slideUp text-[var(--color-text-primary)] dark:[color-scheme:dark]"
          >
            <div className="flex items-center justify-between">
              <h3 className="text-lg font-black">Log Trip Expense</h3>
              <button
                type="button"
                onClick={() => setShowAddModal(false)}
                className="text-[var(--color-text-secondary)] hover:text-[var(--color-text-primary)]"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            <div className="space-y-1">
              <label className={LABEL}>Title / Purpose</label>
              <input
                type="text"
                value={title}
                onChange={e => setTitle(e.target.value)}
                placeholder="e.g. Dinner at Beach Shacks"
                className={FIELD}
                required
              />
            </div>

            <div className="space-y-1">
              <label className={LABEL}>Amount (₹)</label>
              <input
                type="number"
                value={amount}
                onChange={e => setAmount(e.target.value)}
                placeholder="e.g. 1450"
                className={`${FIELD} tabular-nums`}
                required
              />
            </div>

            <div className="space-y-1">
              <label className={LABEL}>Category</label>
              <select
                value={category}
                onChange={e => setCategory(e.target.value as Expense['category'])}
                className={`${FIELD} cursor-pointer`}
              >
                <option value="Food">Food & Dining</option>
                <option value="Transport">Transport & Rides</option>
                <option value="Hotel">Hotels & Stays</option>
                <option value="Activities">Sightseeing & Activities</option>
                <option value="Shopping">Shopping</option>
                <option value="Other">Other</option>
              </select>
            </div>

            <label className="flex items-center gap-2 text-xs text-[var(--color-text-secondary)] cursor-pointer pt-1">
              <input
                type="checkbox"
                checked={isSplit}
                onChange={e => setIsSplit(e.target.checked)}
                className="w-4 h-4 rounded accent-[var(--color-primary)]"
              />
              <span>Split cost evenly among trip members</span>
            </label>

            {saveError && (
              <p role="alert" className="text-xs font-semibold text-[var(--color-danger)]">{saveError}</p>
            )}

            <div className="flex gap-2 pt-2">
              <button
                type="button"
                onClick={() => setShowAddModal(false)}
                className={`flex-1 py-3 rounded-2xl bg-[var(--color-surface-elevated)] border border-[var(--color-border)] font-bold text-xs ${FOCUS}`}
              >
                Cancel
              </button>
              <button
                type="submit"
                className={`flex-1 py-3 rounded-2xl font-black text-xs shadow-xs ${PRIMARY} ${FOCUS}`}
              >
                Save Expense
              </button>
            </div>
          </form>
        </div>
        </Portal>
      )}
    </div>
  );
};
