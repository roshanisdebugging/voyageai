import React from 'react';
import { todayInIndia } from '../../../features/trip/tripRepository';
import type { ItineraryDay } from '../../../features/trip/types';
import { dayLabel } from './itineraryModel';

/** Above this many days the labelled buttons give way to a compact numbered grid. */
const MAX_LABELLED_DAYS = 14;

/** The days of the trip. The selected day is filled; today is ringed and says so. */
export const DayPicker: React.FC<{ days: ItineraryDay[]; selected: number; onSelect: (day: number) => void }> = ({ days, selected, onSelect }) => {
  const today = todayInIndia();
  const compact = days.length > MAX_LABELLED_DAYS;
  const current = days.find((d) => d.dayNumber === selected) ?? days[0];
  const todays = days.find((d) => d.date === today);
  const caption = current
    ? [`Day ${current.dayNumber} of ${days.length}`, dayLabel(current.date), current.date === today ? 'Today' : null].filter(Boolean).join(' · ')
    : null;
  return (
    <div className="d-days">
      <div role="group" aria-label="Days" className={compact ? 'd-days-grid' : 'd-days-row'}>
        {days.map((day) => {
          const isToday = day.date === today;
          const on = day.dayNumber === selected;
          const name = [`Day ${day.dayNumber}`, dayLabel(day.date), isToday ? 'today' : null].filter(Boolean).join(', ');
          return (
            <button
              key={day.id || day.dayNumber}
              type="button"
              onClick={() => onSelect(day.dayNumber)}
              aria-pressed={on}
              aria-current={isToday ? 'date' : undefined}
              aria-label={compact ? name : undefined}
              title={compact ? name : dayLabel(day.date) ?? undefined}
              className="d-day"
              data-today={isToday || undefined}
            >
              {compact ? day.dayNumber : <span>Day {day.dayNumber}</span>}
              {!compact && isToday && <span className="d-day-tag">Today</span>}
            </button>
          );
        })}
      </div>
      {compact && (
        <div className="mt-2 flex min-h-8 items-center justify-between gap-3">
          <p className="text-xs font-bold text-[var(--color-text-secondary)]" aria-live="polite">{caption}</p>
          {todays && todays.dayNumber !== selected && (
            <button type="button" onClick={() => onSelect(todays.dayNumber)} className="d-btn d-btn-plain !min-h-8 !text-xs">
              Go to today (day {todays.dayNumber})
            </button>
          )}
        </div>
      )}
    </div>
  );
};
