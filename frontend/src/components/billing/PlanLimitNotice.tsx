import React from 'react';
import { useNavigate } from 'react-router-dom';
import { CircleArrowUp } from 'lucide-react';
import { useApp } from '../../context/AppContext';

/** The inline "you ran out" box. `upgrade={false}` for messages an upgrade wouldn't fix. */
export const PlanLimitNotice: React.FC<{ message: string; upgrade?: boolean; onNavigate?: () => void }> = ({
  message,
  upgrade = true,
  onNavigate,
}) => {
  const navigate = useNavigate();
  const { setTripView, setNavigationTarget } = useApp();
  return (
    <div role="alert" className="rounded-2xl border border-(--color-border) bg-(--color-surface) p-4 space-y-3 text-left">
      <p className="text-sm font-semibold text-(--color-text-primary)">{message}</p>
      {upgrade && (
        <button
          type="button"
          onClick={() => {
            onNavigate?.();
            setTripView('home'); // a food / rides view would otherwise stay on top
            setNavigationTarget(null);
            navigate('/upgrade');
          }}
          className="inline-flex min-h-11 items-center gap-2 rounded-xl bg-(--color-primary) px-4 text-sm font-bold text-white dark:text-zinc-950"
        >
          <CircleArrowUp className="size-4" aria-hidden="true" />
          Go to Upgrade
        </button>
      )}
    </div>
  );
};
