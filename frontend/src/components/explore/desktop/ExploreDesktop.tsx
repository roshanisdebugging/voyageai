import React, { useLayoutEffect, useRef } from 'react';
import { AlertTriangle, ArrowRight, Map as MapIcon, RefreshCw, SearchX, Sparkles } from 'lucide-react';
import type { ActivityItem, EventItem } from '../../../types';
import type { Trip } from '../../../features/trip/types';
import type { AddToTripState } from '../../../features/trip/useCanAddToTrip';
import { isMockPayload } from '../../../utils/mockIndicator';
import { MockCardAlert } from '../../common/MockCardAlert';
import { LocationNeeded } from '../../common/LocationNeeded';
import { ImageCredit } from '../../common/ImageCredit';
import { CATEGORIES, countIn, emptyTitle, eventsIn, placesIn, spotlightPhoto } from '../exploreModel';
import { EventCard, PlaceCard } from './PlaceCards';
import { Photo } from './Photo';
import '../../../styles/desktop-explore.css';

interface Props {
  mode: 'gps' | 'trip';
  onMode: (mode: 'gps' | 'trip') => void;
  nearName: string;
  trip: Trip | null;
  hasTrip: boolean;
  destination: string;
  loading: boolean;
  failed: boolean;
  onRetry: () => void;
  needsLocation: boolean;
  onLocate: () => void;
  overview: string;
  places: ActivityItem[];
  events: EventItem[];
  category: string;
  onCategory: (category: string) => void;
  addStateFor: (item: ActivityItem | EventItem) => AddToTripState;
  onAdd: (item: ActivityItem | EventItem) => void;
  isSaved: (place: ActivityItem) => boolean;
  onSave: (place: ActivityItem) => void;
  onDirections: (place: ActivityItem) => void;
  focusId?: string;
  cardRef: (id: string, el: HTMLElement | null) => void;
  onMapMode: () => void;
  onPlanTrip: () => void;
  onMyTrips: () => void;
  overlays: React.ReactNode;
}

const Spotlight: React.FC<Pick<Props, 'destination' | 'overview' | 'places' | 'events' | 'trip'>> = ({ destination, overview, places, events, trip }) => {
  const photo = spotlightPhoto(destination, trip, places);
  return (
    <div className="d-glow mt-4">
      <section aria-label={`About ${destination}`} className="d-ex-hero">
        <Photo key={photo?.url ?? destination} url={photo?.url} name={destination || '?'} eager />
        <div className="d-ex-hero-shade" aria-hidden="true" />
        {photo && (
          <div className="d-ex-hero-credit">
            {photo.caption && <span className="d-ex-caption">{photo.caption}</span>}
            <ImageCredit source={photo.source} credit={photo.credit} creditUrl={photo.creditUrl} />
          </div>
        )}
        <div className="d-ex-hero-text">
          <h2>{destination}</h2>
          {overview && <p className="d-ex-overview">{overview}</p>}
          <div className="d-ex-foot">
            {overview && <p className="d-ex-ai"><Sparkles className="size-3.5" aria-hidden="true" /> AI-written</p>}
            <p className="d-ex-stats">
              <span><strong>{places.length}</strong> top {places.length === 1 ? 'place' : 'places'}</span>
              {events.length > 0 && <span><strong>{events.length}</strong> upcoming {events.length === 1 ? 'event' : 'events'}</span>}
            </p>
          </div>
        </div>
      </section>
    </div>
  );
};

const Skeleton: React.FC = () => (
  <div role="status" aria-label="Loading places">
    <div className="d-skeleton d-ex-hero-ghost mt-6" aria-hidden="true"><span /><span /><span /></div>
    <div className="d-skeleton mt-7 h-10 w-full max-w-xl !rounded-[14px]" aria-hidden="true" />
    <div className="d-ex-grid mt-14" aria-hidden="true">
      {Array.from({ length: 12 }, (_, i) => (
        <div key={i} className="d-ex-card">
          <div className="d-skeleton d-ex-media !rounded-none" />
          <div className="d-ex-body d-ex-ghost"><span /><span /><span /></div>
        </div>
      ))}
    </div>
  </div>
);

/** The desktop Explore page: a spotlight, sticky category tabs and photo cards that can go into the trip. */
export const ExploreDesktop: React.FC<Props> = (props) => {
  const { mode, nearName, trip, hasTrip, destination, loading, failed, places, events, category } = props;
  const onTrip = mode === 'trip' && hasTrip;
  const placeName = onTrip ? trip?.destination?.name || destination : nearName;
  const shownPlaces = placesIn(places, category);
  const shownEvents = eventsIn(events, category);
  const nothing = places.length === 0 && events.length === 0;

  // Changing category must not move the page: if the tabs are stuck, start the new list right under them.
  const mark = useRef<HTMLDivElement>(null);
  const realign = useRef(false);
  useLayoutEffect(() => {
    if (!realign.current) return;
    realign.current = false;
    const el = mark.current;
    const scroller = el?.closest('main');
    if (!el || !scroller) return;
    const above = el.getBoundingClientRect().top - scroller.getBoundingClientRect().top;
    if (above < 0) scroller.scrollTop += above;
  }, [category]);
  const choose = (next: string) => {
    if (next === category) return;
    realign.current = true;
    props.onCategory(next);
  };

  const tripProps = (item: ActivityItem | EventItem) => ({
    add: props.addStateFor(item), hasTrip, onAdd: () => props.onAdd(item), onPlanTrip: props.onPlanTrip,
  });

  let body: React.ReactNode;
  if (props.needsLocation) {
    body = <LocationNeeded onLocate={props.onLocate} />;
  } else if (loading) {
    body = <Skeleton />;
  } else if (failed) {
    body = (
      <div role="alert" className="d-card mt-6 flex flex-col items-center gap-3 px-8 py-16 text-center">
        <span className="d-ex-state-icon" data-danger><AlertTriangle className="size-6" aria-hidden="true" /></span>
        <h2 className="text-lg font-extrabold text-[var(--color-text-primary)]">Couldn't load places{placeName ? ` for ${placeName}` : ''}</h2>
        <p className="text-sm text-[var(--color-text-secondary)]">Live highlights aren't available right now. Try again in a minute.</p>
        <button type="button" onClick={props.onRetry} className="d-btn d-btn-soft mt-3 !min-h-12 !px-8">
          <RefreshCw className="size-4" aria-hidden="true" /> Retry
        </button>
      </div>
    );
  } else if (nothing) {
    // Nothing at all: no spotlight or tabs full of zeroes, just the way forward.
    body = (
      <div className="d-ex-empty mt-6">
        <span className="d-ex-state-icon"><SearchX className="size-6" aria-hidden="true" /></span>
        <h2 className="text-lg font-extrabold text-[var(--color-text-primary)]">{emptyTitle('All', placeName, !onTrip)}</h2>
        <p className="max-w-sm text-sm text-[var(--color-text-secondary)]">Nothing came back for this area this time.</p>
        <button type="button" onClick={props.onRetry} className="d-btn d-btn-soft mt-3 !min-h-12 !px-6">
          <RefreshCw className="size-4" aria-hidden="true" /> Try again
        </button>
      </div>
    );
  } else {
    body = (
      <>
        <Spotlight destination={destination} overview={props.overview} places={places} events={events} trip={trip} />
        <div ref={mark} aria-hidden="true" className="mt-4" />
        <div className="d-ex-tabs">
          <div role="group" aria-label="Activity category" className="d-segments d-ex-categories">
            {CATEGORIES.map((item) => (
              <button key={item} type="button" aria-pressed={category === item} onClick={() => choose(item)} className="d-segment">
                {item}<span className="d-segment-count">{countIn(places, events, item)}</span>
              </button>
            ))}
          </div>
        </div>

        <div className="d-ex-results">
          {shownPlaces.length === 0 && shownEvents.length === 0 && (
            <div key={category} className="d-ex-empty">
              <span className="d-ex-state-icon"><SearchX className="size-6" aria-hidden="true" /></span>
              <h2 className="text-lg font-extrabold text-[var(--color-text-primary)]">{emptyTitle(category, placeName, !onTrip)}</h2>
              <p className="max-w-sm text-sm text-[var(--color-text-secondary)]">Other categories have something to see.</p>
              <button type="button" onClick={() => choose('All')} className="d-btn d-btn-soft mt-3 !min-h-12 !px-6">
                Show all {countIn(places, events, 'All')} <ArrowRight className="size-4" aria-hidden="true" />
              </button>
            </div>
          )}

          {shownPlaces.length > 0 && (
            <section aria-labelledby="explore-places">
              <div className="d-ex-heading">
                <h2 id="explore-places">Must-visit places</h2>
                <p>AI suggestions: check times and prices.</p>
              </div>
              <div key={category} className="d-ex-grid d-rise">
                {shownPlaces.map((place) => isMockPayload(place)
                  ? <MockCardAlert key={place.id} title={place.title} location={place.location} headsUp={place.description || 'MOCK: Live data failed to fetch from backend'} />
                  : <PlaceCard key={`${place.id}-${place.title}`} place={place} {...tripProps(place)}
                      saved={props.isSaved(place)} onSave={() => props.onSave(place)} onDirections={() => props.onDirections(place)}
                      focused={props.focusId === place.id} cardRef={(el) => props.cardRef(place.id, el)} />)}
              </div>
            </section>
          )}

          {shownEvents.length > 0 && (
            <section aria-labelledby="explore-events" className={shownPlaces.length > 0 ? 'mt-8' : ''}>
              <div className="d-ex-heading">
                <h2 id="explore-events">Events &amp; festivals</h2>
                <p>{shownEvents.length} upcoming</p>
              </div>
              <div key={category} className="d-ex-grid d-rise">
                {shownEvents.map((event) => <EventCard key={`${event.id}-${event.title}`} event={event} {...tripProps(event)} />)}
              </div>
            </section>
          )}
        </div>
      </>
    );
  }

  return (
    <div className="d-explore mx-auto w-full max-w-[72rem] pb-12 min-[120rem]:max-w-[96rem]">
      <header className="flex flex-wrap items-center gap-x-6 gap-y-3">
        <div className="min-w-0">
          <h1 className="text-[30px] font-extrabold leading-9 text-[var(--color-text-primary)]">Explore</h1>
          <p className="mt-1 text-sm text-[var(--color-text-secondary)] wrap-anywhere">
            {placeName ? (onTrip ? `Your trip to ${placeName}` : `Near ${placeName}`) : 'Places worth your time'}
          </p>
        </div>
        <div role="group" aria-label="Where to explore" className="d-segments">
          <button type="button" className="d-segment" aria-pressed={!onTrip} onClick={() => props.onMode('gps')}>Near me</button>
          {hasTrip
            ? <button type="button" className="d-segment" aria-pressed={onTrip} onClick={() => props.onMode('trip')}><span className="max-w-40 truncate">Trip · {trip?.destination?.name}</span></button>
            : <button type="button" className="d-segment" onClick={props.onMyTrips}>Plan a trip</button>}
        </div>
        <button type="button" onClick={props.onMapMode} className="d-btn d-btn-plain ml-auto">
          <MapIcon className="size-4" aria-hidden="true" /> Map Mode
        </button>
      </header>
      {body}
      {props.overlays}
    </div>
  );
};
