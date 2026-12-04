import React from 'react';
import { Bus, Car, ChevronDown, Plane, TrainFront } from 'lucide-react';
import type { Trip, TripTransport } from '../../../features/trip/types';
import { tripCoverFrom } from '../../../utils/imageSources';
import { ImageCredit } from '../../common/ImageCredit';
import { SafeImage } from '../../common/SafeImage';
import { Trip3DFlyoverButton } from '../../map/Trip3DFlyover';
import { formatDateRange } from '../../home/tripDates';
import { inr } from '../budgetStrip';
import { TripBudgetStrip } from '../TripBudgetStrip';
import { transportDetails } from './itineraryModel';

/** Trip summary, budget and booking status as one card, divided by hairlines. */
export const TripStack: React.FC<{ trip: Trip; dayCount: number | null; travellers: number; booking: React.ReactNode; compact?: boolean }> = ({ trip, dayCount, travellers, booking, compact }) => {
  const cover = tripCoverFrom(trip);
  const destName = trip.destination?.name || 'Trip Destination';
  const facts = [formatDateRange(trip.startDate, trip.endDate), dayCount ? `${dayCount} days` : null, travellers > 0 ? `${travellers} travellers` : null].filter(Boolean);
  return (
    <section aria-label="Trip summary" className="d-card d-stack shrink-0 overflow-hidden" data-compact={compact || undefined}>
      {compact ? (
        <div className="flex items-center gap-3 px-5 py-2.5">
          <div className="size-10 shrink-0 overflow-hidden rounded-xl">
            <SafeImage src={cover.url} alt="" placeholderName="" category="heritage" loading="eager" />
          </div>
          <div className="min-w-0">
            <h2 className="truncate text-sm font-extrabold text-[var(--color-text-primary)]">{trip.title || `${destName} Tour Package`}</h2>
            <p className="truncate text-xs font-semibold text-[var(--color-text-secondary)]">{trip.origin?.name ? `${trip.origin.name} → ${destName}` : destName}</p>
          </div>
          <ImageCredit source={cover.source} credit={cover.credit} creditUrl={cover.creditUrl} className="ml-auto shrink-0 self-start" />
        </div>
      ) : (<>
      <div className="relative flex h-36 flex-col justify-end overflow-hidden">
        <div className="absolute inset-0">
          <SafeImage src={cover.url} alt={trip.coverMedia?.alt || destName} placeholderName="" category="heritage" loading="eager" />
        </div>
        <div className="absolute inset-0 bg-gradient-to-t from-[#0c1512]/90 via-[#0c1512]/40 to-transparent" aria-hidden="true" />
        <ImageCredit source={cover.source} credit={cover.credit} creditUrl={cover.creditUrl} className="absolute right-3 top-3" />
        <div className="relative px-5 pb-4 text-white [text-shadow:0_1px_10px_rgba(12,21,18,0.6)]">
          {/* The starting city only when the trip has one (booking step 1) */}
          <p className="truncate text-xs font-bold text-white/80">{trip.origin?.name ? `${trip.origin.name} → ${destName}` : destName}</p>
          <h2 className="mt-1 text-lg font-extrabold leading-6 wrap-anywhere">{trip.title || `${destName} Tour Package`}</h2>
        </div>
      </div>
      <p className="px-5 py-3 text-xs font-semibold text-[var(--color-text-secondary)]">{facts.join(' · ')}</p>
      </>)}
      {/* Optional, VITE_MAP_3D=true only */}
      <Trip3DFlyoverButton />
      <TripBudgetStrip />
      {booking}
    </section>
  );
};

const ICONS = { FLIGHT: Plane, TRAIN: TrainFront, BUS: Bus } as const;

/** Suggested ways there: route, duration and price on a line each; the rest when opened. */
export const GettingThere: React.FC<{ trip: Trip; transports: TripTransport[] }> = ({ trip, transports }) => {
  if (transports.length === 0) return null;
  return (
    <section aria-label="Getting there" className="d-card shrink-0 p-2">
      <h2 className="px-3 pb-1 pt-3 text-xs font-bold uppercase tracking-[0.12em] text-[var(--color-text-secondary)]">
        Getting there{trip.origin?.name ? ` from ${trip.origin.name}` : ''}
      </h2>
      <ul>
        {transports.map((t) => {
          const Icon = ICONS[t.transportType as keyof typeof ICONS] ?? Car;
          const { duration, note } = transportDetails(t.bookingReference);
          const route = `${t.pickupLocation} → ${t.dropoffLocation}`;
          return (
            <li key={t.id} className="border-t border-[var(--d-line)] first:border-t-0">
              <details className="d-transport">
                <summary>
                  <span className="d-transport-icon"><Icon className="size-4" aria-hidden="true" /></span>
                  <span className="min-w-0 flex-1">
                    <span className="d-transport-route">{route}</span>
                    <span className="block text-xs text-[var(--color-text-secondary)]">{duration ?? 'Duration —'}</span>
                    <span className="block text-sm font-extrabold tabular-nums text-[var(--color-text-primary)]">
                      {t.estimatedFare > 0 ? `~${inr(t.estimatedFare)}` : <span className="text-xs font-medium text-[var(--color-text-secondary)]">Fare —</span>}
                    </span>
                  </span>
                  <ChevronDown className="d-transport-chevron size-4 shrink-0" aria-hidden="true" />
                </summary>
                <div className="space-y-1 pb-3 pl-14 pr-3 text-xs leading-5 text-[var(--color-text-secondary)]">
                  <p className="font-bold text-[var(--color-text-primary)] wrap-anywhere">{t.providerName}</p>
                  {note && <p className="wrap-anywhere">{note}</p>}
                  {t.estimatedFare > 0 && <p>Estimated one-way fare for the whole group.</p>}
                </div>
              </details>
            </li>
          );
        })}
      </ul>
      <p className="px-3 pb-2 pt-1 text-[11px] leading-4 text-[var(--color-text-secondary)]">Suggested by AI to fit your budget. Fares are estimates for the whole group, one way.</p>
    </section>
  );
};
