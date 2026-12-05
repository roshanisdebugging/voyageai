import React from 'react';
import { useNavigate } from 'react-router-dom';
import { AlertTriangle, Archive, ArrowRight, History, Luggage, Plus, RefreshCw, CalendarClock } from 'lucide-react';
import { useAppDispatch, useAppSelector } from '../../../store/hooks';
import { fetchUserTrips } from '../../../store/reducers/tripsSlice';
import type { Trip } from '../../../features/trip/types';
import { TRIP_TABS, desktopTripsForTab, featuredTripId, orderedForTab, tripsSummary, type TripTab } from '../tripsModel';
import { TripCard } from './TripCard';
import '../../../styles/desktop-trips.css';

interface Props {
  trips: Trip[];
  tab: TripTab;
  onTab: (tab: TripTab) => void;
  onOpen: (trip: Trip) => void;
  onArchive: (trip: Trip) => void;
  onDelete: (trip: Trip) => void;
  /** A delete or archive the server refused. */
  actionError: string | null;
  /** The confirmation dialog shared with the phone layout. */
  overlays: React.ReactNode;
}

const Skeleton: React.FC = () => (
  <div role="status" aria-label="Loading your trips" className="d-trip-grid mt-6">
    {[0, 1, 2, 3, 4].map((i) => (
      <div key={i} className="d-skeleton d-trip d-trip-ghost" data-featured={i === 0 || undefined} aria-hidden="true">
        <span /><span /><span />
      </div>
    ))}
  </div>
);

/** What an empty tab says, and its one way forward. */
function emptyContent(tab: TripTab, trips: Trip[]) {
  const none = trips.length === 0;
  const upcoming = desktopTripsForTab(trips, 'UPCOMING').length;
  const active = desktopTripsForTab(trips, 'ACTIVE').length;
  const plan = { label: none ? 'Plan your first trip' : 'Plan a trip', to: null as TripTab | null };
  const current = upcoming > 0 ? { label: 'View upcoming trips', to: 'UPCOMING' as TripTab }
    : active > 0 ? { label: 'View active trips', to: 'ACTIVE' as TripTab }
    : plan;
  switch (tab) {
    case 'ACTIVE':
      return { Icon: Luggage, title: 'No trip under way', text: 'A trip moves here on its start date.', action: current };
    case 'UPCOMING':
      return { Icon: CalendarClock, title: 'No upcoming trips', text: 'Trips that start after today show up here.', action: plan };
    case 'PAST':
      return { Icon: History, title: 'No past trips yet', text: 'A trip moves here after its end date.', action: current };
    default:
      return { Icon: Archive, title: 'Nothing archived', text: 'Archived trips are kept out of the other tabs.', action: current };
  }
}

/** The desktop My Trips page: a collection of photo cards. */
export const TripsDesktop: React.FC<Props> = ({ trips, tab, onTab, onOpen, onArchive, onDelete, actionError, overlays }) => {
  const navigate = useNavigate();
  const dispatch = useAppDispatch();
  const { isInitialized, error } = useAppSelector((s) => s.trips);
  const retry = () => { dispatch(fetchUserTrips({ force: true })); };

  const failed = !isInitialized && Boolean(error);
  const loading = !isInitialized && !error;
  const list = orderedForTab(trips, tab);
  const featuredId = featuredTripId(list, tab);
  const ordered = featuredId ? [...list.filter((t) => t.id === featuredId), ...list.filter((t) => t.id !== featuredId)] : list;

  let body: React.ReactNode;
  if (failed) {
    body = (
      <div role="alert" className="d-card mt-6 flex flex-col items-center gap-3 px-8 py-16 text-center">
        <span className="d-trip-state-icon" data-danger><AlertTriangle className="size-6" aria-hidden="true" /></span>
        <h2 className="text-lg font-extrabold text-[var(--color-text-primary)]">Couldn't load your trips</h2>
        <p className="text-sm text-[var(--color-text-secondary)]">Check your connection and try again.</p>
        <button type="button" onClick={retry} className="d-btn d-btn-soft mt-3 !min-h-12 !px-8">
          <RefreshCw className="size-4" aria-hidden="true" /> Retry
        </button>
      </div>
    );
  } else if (loading) {
    body = <Skeleton />;
  } else if (trips.length === 0 && tab === 'ACTIVE') {
    // Nothing anywhere yet: the page opens like the front of an empty album.
    body = (
      <div className="d-glow d-rise mt-6">
        <section className="d-trip-first">
          <span className="d-trip-first-icon"><Luggage className="size-6" aria-hidden="true" /></span>
          <h2 className="mt-6 text-[30px] font-extrabold leading-9">Your travel collection starts here</h2>
          <p className="mt-2 max-w-md text-sm text-white/80">Plan a trip and it appears here with its days, places and budget.</p>
          <button type="button" onClick={() => navigate('/trips/new')} className="d-btn mt-8 !min-h-12 bg-white !px-6 !text-sm text-[#173d34] hover:bg-[#E8F0EE] focus-visible:!outline-white">
            Plan your first trip <ArrowRight className="size-4" aria-hidden="true" />
          </button>
        </section>
      </div>
    );
  } else if (ordered.length === 0) {
    const empty = emptyContent(tab, trips);
    body = (
      <div key={tab} className="d-trip-empty mt-6">
        <span className="d-trip-state-icon"><empty.Icon className="size-6" aria-hidden="true" /></span>
        <h2 className="text-lg font-extrabold text-[var(--color-text-primary)]">{empty.title}</h2>
        <p className="max-w-sm text-sm text-[var(--color-text-secondary)]">{empty.text}</p>
        <button type="button" onClick={() => (empty.action.to ? onTab(empty.action.to) : navigate('/trips/new'))} className="d-btn d-btn-soft mt-3 !min-h-12 !px-6">
          {empty.action.label} <ArrowRight className="size-4" aria-hidden="true" />
        </button>
      </div>
    );
  } else {
    body = (
      <div key={tab} className="d-trip-grid d-rise mt-6">
        {ordered.map((trip) => (
          <TripCard key={trip.id} trip={trip} featured={trip.id === featuredId}
            onOpen={() => onOpen(trip)} onArchive={() => onArchive(trip)} onDelete={() => onDelete(trip)} />
        ))}
      </div>
    );
  }

  return (
    <div className="d-trips mx-auto w-full max-w-[72rem] pb-12">
      <header className="flex flex-wrap items-center justify-between gap-x-6 gap-y-3">
        <div className="min-w-0">
          <h1 className="text-[30px] font-extrabold leading-9 text-[var(--color-text-primary)]">My Trips</h1>
          {isInitialized
            ? <p className="mt-1 text-sm text-[var(--color-text-secondary)]">{tripsSummary(trips)}</p>
            : loading ? <div className="d-skeleton mt-2 h-4 w-48 !rounded-full" aria-hidden="true" />
            : null}
        </div>
        <button type="button" onClick={() => navigate('/trips/new')} className="d-btn d-btn-primary">
          <Plus className="size-4" aria-hidden="true" /> New Trip
        </button>
      </header>

      <div role="group" aria-label="Trip status" className="d-segments mt-6">
        {TRIP_TABS.map((item) => (
          <button key={item.id} type="button" aria-pressed={tab === item.id} onClick={() => onTab(item.id)} className="d-segment">
            {item.label}
            {isInitialized && <span className="d-segment-count">{desktopTripsForTab(trips, item.id).length}</span>}
          </button>
        ))}
      </div>

      {(actionError || (isInitialized && error)) && (
        <div role="alert" className="d-card mt-4 flex flex-wrap items-center gap-3 px-4 py-2 text-sm font-semibold text-[var(--color-text-primary)]">
          <AlertTriangle className="size-4 shrink-0 text-rose-600 dark:text-rose-400" aria-hidden="true" />
          <span className="min-w-0 flex-1 py-2">{actionError ?? "Couldn't refresh your trips. This is the last list we loaded."}</span>
          {!actionError && <button type="button" onClick={retry} className="d-btn d-btn-soft">Retry</button>}
        </div>
      )}

      {body}
      {overlays}
    </div>
  );
};
