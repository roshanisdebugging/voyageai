import React from 'react';
import { useTripTools } from './tripTools';

/** Desktop: Food, Rides and Expenses at the top of a trip page's right column. */
export const TripToolsRow: React.FC = () => {
  const { tools, openTool, showTripTools } = useTripTools();
  if (!showTripTools) return null;
  return (
    <nav aria-label="Trip tools" className="d-card grid shrink-0 grid-cols-3 gap-1 p-2">
      {tools.map((tool) => (
        <button
          key={tool.label}
          type="button"
          onClick={() => openTool(tool.path)}
          aria-current={tool.active ? 'page' : undefined}
          className={`flex min-h-14 flex-col items-center justify-center gap-1 rounded-xl text-[11px] leading-tight transition-colors duration-150 ${
            tool.active
              ? 'bg-[var(--d-soft)] text-[var(--color-primary)] font-extrabold'
              : 'text-[var(--color-text-secondary)] font-semibold hover:bg-[var(--d-soft)] hover:text-[var(--color-text-primary)]'
          }`}
        >
          <tool.icon className="size-5" aria-hidden="true" />
          <span>{tool.label}</span>
        </button>
      ))}
    </nav>
  );
};
