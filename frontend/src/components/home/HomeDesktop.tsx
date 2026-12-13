import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowRight, CalendarDays, Clock, MapPin, Navigation, RefreshCw, Star } from 'lucide-react';
import { useApp } from '../../context/AppContext';
import { useTrip } from '../../features/trip/TripContext';
import type { Trip } from '../../features/trip/types';
import { todayInIndia } from '../../features/trip/tripRepository';
import { useAppSelector } from '../../store/hooks';
import { selectTripDetail } from '../../store/reducers/tripDetailsSlice';
import { budgetStripModel, inr, plannedCost, spentTotal } from '../itinerary/budgetStrip';
import { tripCoverFrom } from '../../utils/imageSources';
import { SafeImage } from '../common/SafeImage';
import { ImageCredit } from '../common/ImageCredit';
import type { PlaceDetailItem } from '../common/PlaceDetailSheet';
import { GoogleMapsAttribution } from '../common/GoogleMapsAttribution';
import { isMockPayload } from '../../utils/mockIndicator';
import { TripSpotlightBanner } from './TripSpotlightBanner';
import { formatDateRange, parseISODate, tripStatus, MONTHS } from './tripDates';
import { nextActivity } from '../itinerary/desktop/itineraryModel';
import { minutesNowInIndia } from '../../features/trip/activityOrder';

interface Props {
  greeting: string;
  firstName: string;
  nearbyPlaces: PlaceDetailItem[];
  onDetails: (place: PlaceDetailItem) => void;
}

const heroShape = 'relative flex h-[18rem] flex-col justify-end overflow-hidden rounded-[28px] min-[120rem]:h-[23rem]';

const TripHero: React.FC<{ trip: Trip }> = ({ trip }) => {
  const navigate = useNavigate();
  const cover = tripCoverFrom(trip);
  const status = tripStatus(trip.startDate, trip.endDate);
  const dates = formatDateRange(trip.startDate, trip.endDate);
  const travellers = ((trip.adultsCount ?? 0) + (trip.childrenCount ?? 0)) || trip.travelers?.length || 0;
  const facts = [dates, trip.totalDays ? `${trip.totalDays} days` : null, travellers ? `${travellers} travellers` : null].filter(Boolean);
  return (
    <div className="d-glow">
      <section aria-label="Active trip" className={`${heroShape} shadow-[var(--d-shadow)]`}>
        <div className="absolute inset-0">
          <SafeImage src={cover.url} alt={trip.coverMedia?.alt || trip.destination.name} placeholderName="" category="heritage" loading="eager" />
        </div>
        <div className="absolute inset-0 bg-gradient-to-t from-[#0c1512]/85 via-[#0c1512]/30 via-45% to-transparent" aria-hidden="true" />
        <ImageCredit source={cover.source} credit={cover.credit} creditUrl={cover.creditUrl} className="absolute right-4 top-4" />
        <div className="relative flex flex-wrap items-end justify-between gap-6 p-8 text-white [text-shadow:0_1px_12px_rgba(12,21,18,0.5)]">
          <div className="min-w-0 flex-1 basis-80">
            {status && <span className="inline-block rounded-full bg-white/18 px-3 py-1 text-xs font-bold backdrop-blur-md">{status}</span>}
            <h2 className="mt-3 text-[44px] font-extrabold leading-[48px] wrap-anywhere">{trip.destination.name}</h2>
            <p className="mt-2 text-lg font-semibold leading-6 text-white/90 wrap-anywhere">{trip.title}</p>
            <p className="mt-1 text-sm text-white/75">{facts.join(' · ')}</p>
          </div>
          <button
            type="button"
            onClick={() => navigate('/trip/itinerary')}
            className="d-btn !min-h-12 shrink-0 bg-white !px-6 !text-sm text-[#173d34] shadow-lg [text-shadow:none] hover:bg-[#E8F0EE] focus-visible:!outline-white"
          >
            View trip plan <ArrowRight className="size-4" aria-hidden="true" />
          </button>
        </div>
      </section>
    </div>
  );
};

/** No ongoing or upcoming trip: the one thing to do is plan one. */
const PlanHero: React.FC = () => {
  const navigate = useNavigate();
  return (
    <div className="d-glow">
      <section aria-label="Plan a trip" className={`${heroShape} !h-60 bg-gradient-to-br from-[#1F2522] via-[#2C504A] to-[#487C74] p-8 text-white shadow-[var(--d-shadow)]`}>
        <h2 className="text-[44px] font-extrabold leading-[48px]">No current trip</h2>
        <p className="mt-2 max-w-lg text-sm text-white/80">
          You have no ongoing or upcoming trips. Plan your next one and we'll build the itinerary for you.
        </p>
        <button
          type="button"
          onClick={() => navigate('/trips/new')}
          className="d-btn mt-6 !min-h-12 self-start bg-white !px-6 !text-sm text-[#173d34] shadow-lg hover:bg-[#E8F0EE] focus-visible:!outline-white"
        >
          Plan a trip <ArrowRight className="size-4" aria-hidden="true" />
        </button>
      </section>
    </div>
  );
};

const cardTitle = 'text-xs font-bold uppercase tracking-[0.12em] text-[var(--color-text-secondary)]';

const BudgetCard: React.FC<{ trip: Trip }> = ({ trip }) => {
  const navigate = useNavigate();
  const { currentItinerary, expenses } = useTrip();
  const loaded = useAppSelector((s) => Boolean(selectTripDetail(s, trip.id)?.packageFetchedAt));
  const m = budgetStripModel(trip.budget?.targetAmount, plannedCost(currentItinerary), spentTotal(expenses));
  const left = m.budget - m.spent;
  const rows: [string, string][] = [
    ['Budget', m.hasBudget ? inr(m.budget) : 'No budget set'],
    ['Planned', m.planned === null ? '—' : inr(m.planned)],
    [m.hasBudget && left < 0 ? 'Over by' : 'Left', m.hasBudget && loaded ? inr(Math.abs(left)) : '—'],
  ];
  return (
    <section aria-label="Trip budget" className="d-card d-lift flex flex-col gap-4 p-6">
      <h2 className={cardTitle}>Budget</h2>
      <p className="text-[32px] font-extrabold leading-9 text-[var(--color-text-primary)] tabular-nums">
        {loaded ? inr(m.spent) : '—'}
        <span className="ml-2 text-sm font-semibold text-[var(--color-text-secondary)]">spent</span>
      </p>
      {m.hasBudget && (
        <div className="space-y-2">
        <div role="progressbar" aria-label="Spent of budget" aria-valuemin={0} aria-valuemax={100} aria-valuenow={m.spentPct} className="relative h-2 overflow-hidden rounded-full bg-[var(--d-page)]">
          {m.planned !== null && <div className="absolute inset-y-0 left-0 rounded-full bg-[var(--color-primary)] opacity-25" style={{ width: `${m.plannedPct}%` }} />}
          <div className={`absolute inset-y-0 left-0 rounded-full ${left < 0 ? 'bg-rose-500' : 'bg-[var(--color-primary)]'}`} style={{ width: loaded ? `${m.spentPct}%` : 0 }} />
        </div>
        <p className="text-xs text-[var(--color-text-secondary)] tabular-nums">
          {loaded ? `${m.spentPct}% of ${inr(m.budget)} spent` : '—'}
          {m.overBudget && <span className="font-semibold text-rose-700 dark:text-rose-400"> · Over budget</span>}
        </p>
        </div>
      )}
      <dl className="mt-auto grid grid-cols-3 gap-2">
        {rows.map(([label, value]) => (
          <div key={label} className="min-w-0 rounded-xl bg-[var(--d-page)] px-3 py-3">
            <dt className="text-xs text-[var(--color-text-secondary)]">{label}</dt>
            <dd className="mt-1 text-sm font-extrabold text-[var(--color-text-primary)] tabular-nums wrap-anywhere">{value}</dd>
          </div>
        ))}
      </dl>
      <button type="button" onClick={() => navigate(m.hasBudget ? '/trip/expenses' : '/trip')} className="d-btn d-btn-plain -mb-2 -ml-2.5 self-start">
        {m.hasBudget ? 'Expense Ledger' : 'Set budget'} <ArrowRight className="size-4" aria-hidden="true" />
      </button>
    </section>
  );
};

/** Today's next stop while the trip is on; before it starts, the first stop of day 1. */
const NextStopCard: React.FC<{ trip: Trip }> = ({ trip }) => {
  const navigate = useNavigate();
  const { openInAppNavigation } = useApp();
  const { currentItinerary, refetchItinerary } = useTrip();
  const detail = useAppSelector((s) => selectTripDetail(s, trip.id));
  const [retrying, setRetrying] = useState(false);
  const days = currentItinerary?.days || [];

  if (days.length === 0) {
    const generating = trip.itineraryStatus === 'GENERATING';
    if (!generating && !detail?.loadError && !detail?.fetchedAt) return <div role="status" aria-label="Loading itinerary" className="d-skeleton min-h-60" />;
    return (
      <section aria-label="Next stop" className="d-card flex min-h-60 flex-col items-start justify-center gap-3 p-6">
        <h2 className="text-lg font-extrabold text-[var(--color-text-primary)]">{generating ? 'Generating AI Itinerary...' : "Couldn't load your itinerary"}</h2>
        {!generating && (
          <button
            type="button"
            disabled={retrying}
            onClick={async () => { setRetrying(true); try { await refetchItinerary(trip.id); } finally { setRetrying(false); } }}
            className="d-btn d-btn-soft"
          >
            <RefreshCw className={`size-4 ${retrying ? 'animate-spin motion-reduce:animate-none' : ''}`} aria-hidden="true" /> Retry
          </button>
        )}
      </section>
    );
  }

  const today = todayInIndia();
  const todays = days.find((d) => d.date === today);
  const day = todays ?? (trip.startDate > today ? days[0] : undefined);
  if (!day) return null;
  const nextId = todays ? nextActivity(days, trip.startDate, today, minutesNowInIndia())?.id : day.activities[0]?.id;
  const stop = day.activities.find((a) => a.id === nextId);
  const date = parseISODate(day.date);
  const when = [`Day ${day.dayNumber}`, date ? `${date.getDate()} ${MONTHS[date.getMonth()]}` : null].filter(Boolean).join(' · ');
  const later = stop ? day.activities.slice(day.activities.indexOf(stop) + 1).filter((a) => !(todays && a.isDone)).slice(0, 2) : [];

  return (
    <section aria-label="Next stop" className="d-card d-lift flex flex-col gap-4 p-6">
      <div className="flex items-center justify-between gap-3">
        <h2 className={cardTitle}>{todays ? 'Next today' : 'First up'}</h2>
        <span className="flex items-center gap-1.5 text-xs font-semibold text-[var(--color-text-secondary)]"><CalendarDays className="size-3.5" aria-hidden="true" />{when}</span>
      </div>
      {stop ? (
        <div className="min-w-0">
          <p className="flex items-center gap-1.5 text-xs font-bold text-[var(--color-primary)]"><Clock className="size-3.5" aria-hidden="true" />{stop.timeSlot || 'Flexible'}</p>
          <h3 className="mt-1 text-xl font-extrabold leading-7 text-[var(--color-text-primary)] wrap-anywhere">{stop.title}</h3>
          {stop.locationName && <p className="mt-1 flex items-center gap-1.5 text-sm text-[var(--color-text-secondary)]"><MapPin className="size-3.5 shrink-0" aria-hidden="true" /><span className="truncate">{stop.locationName}</span></p>}
        </div>
      ) : (
        <p className="text-base font-bold text-[var(--color-text-primary)]">{day.activities.every((a) => a.isDone) ? 'All done for today' : 'No more stops today'}</p>
      )}
      {later.length > 0 && (
        <ul className="space-y-2 border-t border-[var(--d-line)] pt-3">
          {later.map((a) => (
            <li key={a.id} className="flex items-baseline gap-3 text-sm">
              <span className="w-20 shrink-0 text-xs font-semibold text-[var(--color-text-secondary)]">{a.timeSlot || 'Flexible'}</span>
              <span className="truncate font-medium text-[var(--color-text-primary)]">{a.title}</span>
            </li>
          ))}
        </ul>
      )}
      <div className="mt-auto flex gap-2">
        {stop && (
          <button
            type="button"
            disabled={!stop.latitude || !stop.longitude}
            onClick={() => stop.latitude && stop.longitude && openInAppNavigation({ title: stop.title, locationName: stop.locationName || trip.destination.name, coordinates: [stop.latitude, stop.longitude], dayNumber: day.dayNumber })}
            className="d-btn d-btn-soft"
          >
            <Navigation className="size-4" aria-hidden="true" /> Directions
          </button>
        )}
        <button type="button" onClick={() => navigate(`/trip/itinerary?day=${day.dayNumber}`)} className="d-btn d-btn-plain">
          Day {day.dayNumber} <ArrowRight className="size-4" aria-hidden="true" />
        </button>
      </div>
    </section>
  );
};

const NearbyGrid: React.FC<{ places: PlaceDetailItem[]; onDetails: (p: PlaceDetailItem) => void }> = ({ places, onDetails }) => {
  const { openInAppNavigation } = useApp();
  return (
    <section aria-label="Near you" className="space-y-4">
      <h2 className="text-lg font-extrabold leading-6 text-[var(--color-text-primary)]">Near you</h2>
      <ul className="grid list-none grid-cols-[repeat(auto-fill,minmax(15rem,1fr))] gap-4">
        {places.map((poi) => (
          <li key={poi.id} className="d-card d-lift flex flex-col gap-3 p-5">
            <div className="flex items-center justify-between gap-3 text-xs font-bold">
              <span className="truncate capitalize text-[var(--color-primary)]">{(poi.category || 'Attraction').toLowerCase()}</span>
              <span className="flex shrink-0 items-center gap-2 text-[var(--color-text-secondary)] tabular-nums">
                {poi.rating ? <span className="flex items-center gap-1"><Star className="size-3.5 fill-amber-500 text-amber-500" aria-hidden="true" />{Number(poi.rating).toFixed(1)}</span> : null}
                {poi.distanceText}
              </span>
            </div>
            <div className="min-w-0">
              <h3 className="line-clamp-1 text-base font-extrabold text-[var(--color-text-primary)]">{poi.name}</h3>
              <p className="mt-1 line-clamp-2 text-xs leading-4 text-[var(--color-text-secondary)]">{poi.address || 'Address unavailable'}</p>
              {isMockPayload(poi) && <p className="mt-1 text-xs font-bold text-amber-700 dark:text-amber-300">Demo Spot</p>}
            </div>
            <div className="mt-auto flex gap-2">
              <button
                type="button"
                disabled={typeof poi.latitude !== 'number' || typeof poi.longitude !== 'number'}
                onClick={() => typeof poi.latitude === 'number' && typeof poi.longitude === 'number' && openInAppNavigation({ title: poi.name, locationName: poi.address || poi.name, coordinates: [poi.latitude, poi.longitude] })}
                className="d-btn d-btn-soft flex-1"
              >
                <Navigation className="size-4" aria-hidden="true" /> Directions
              </button>
              <button type="button" onClick={() => onDetails(poi)} className="d-btn d-btn-plain">Details</button>
            </div>
          </li>
        ))}
      </ul>
      <p data-places-attribution className="text-xs text-[var(--color-text-secondary)]">Places data: <GoogleMapsAttribution /></p>
    </section>
  );
};

/** The desktop Home: a dashboard that scrolls with the page, built only from data the app already has. */
export const HomeDesktop: React.FC<Props> = ({ greeting, firstName, nearbyPlaces, onDetails }) => {
  const { currentTrip, isLoading } = useTrip();
  const { userLocation, userLocationName } = useApp();
  return (
    <div className="d-rise mx-auto w-full max-w-[76rem] space-y-8 pb-12">
      <header>
        <h1 className="text-[30px] font-extrabold leading-9 text-[var(--color-text-primary)]">{greeting}, {firstName}</h1>
        <p className="mt-1 text-sm text-[var(--color-text-secondary)]">Where would you like to explore today?</p>
      </header>

      {currentTrip ? <TripHero trip={currentTrip} /> : isLoading ? <div role="status" aria-label="Loading your trips" className="d-skeleton h-[18rem] !rounded-[28px] min-[120rem]:h-[23rem]" /> : <PlanHero />}

      {currentTrip && (
        <div className="grid grid-cols-1 gap-6 min-[80rem]:grid-cols-[minmax(0,5fr)_minmax(0,7fr)]">
          <BudgetCard trip={currentTrip} />
          <NextStopCard key={currentTrip.id} trip={currentTrip} />
        </div>
      )}

      {(currentTrip || userLocation) && (
        <TripSpotlightBanner
          layout="grid"
          destination={currentTrip ? (currentTrip.destination?.name || currentTrip.title) : userLocationName}
          latitude={currentTrip?.destination?.latitude ?? userLocation?.[0]}
          longitude={currentTrip?.destination?.longitude ?? userLocation?.[1]}
          startDate={currentTrip?.startDate}
          endDate={currentTrip?.endDate}
          isLocalMode={!currentTrip}
        />
      )}

      {nearbyPlaces.length > 0 && <NearbyGrid places={nearbyPlaces} onDetails={onDetails} />}
    </div>
  );
};
