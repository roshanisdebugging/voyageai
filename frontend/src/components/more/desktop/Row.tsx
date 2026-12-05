import React from 'react';

/** One setting: its name and a short line on the left, the control on the right. */
export const Row: React.FC<{ id?: string; label: string; description?: React.ReactNode; stacked?: boolean; children: React.ReactNode }> =
  ({ id, label, description, stacked, children }) => (
    <div className="d-set-row" data-stacked={stacked || undefined}>
      <div className="d-set-label">
        <h3 id={id}>{label}</h3>
        {description && <p>{description}</p>}
      </div>
      <div className="d-set-control">{children}</div>
    </div>
  );
