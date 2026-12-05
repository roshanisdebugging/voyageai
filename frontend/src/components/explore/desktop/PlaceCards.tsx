import React from 'react';
import { Bookmark, Check, MapPin, Navigation, Plus } from 'lucide-react';
import type { ActivityItem, EventItem } from '../../../types';
import type { AddToTripState } from '../../../features/trip/useCanAddToTrip';
import { ImageCredit } from '../../common/ImageCredit';
import { eventDate, eventPrice, placePrice } from '../exploreModel';
import { Photo } from './Photo';

interface TripAction {
  add: AddToTripState;
  hasTrip: boolean;
  onAdd: () => void;
  onPlanTrip: () => void;
}

/** The main thing to do with a card: put it in the trip, or say why that isn't offered. */
const AddAction: React.FC<TripAction & { title: string }> = ({ add, hasTrip, onAdd, onPlanTrip, title }) => {
  if (add.addedDay !== undefined) {
    return <p className="d-ex-added" role="status"><Check className="size-4" aria-hidden="true" /> Added to Day {add.addedDay}</p>;
  }
  if (add.canAdd || !hasTrip) {
    return (
      <button type="button" className="d-btn d-btn-soft d-ex-add" onClick={add.canAdd ? onAdd : onPlanTrip}
        aria-label={add.canAdd ? `Add ${title} to trip` : 'Plan a trip'}>
        <Plus className="size-4" aria-hidden="true" /> {add.canAdd ? 'Add to trip' : 'Plan a trip'}
      </button>
    );
  }
  return <p className="d-ex-hint">{add.hint}</p>;
};

interface PlaceProps extends TripAction {
  place: ActivityItem;
  saved: boolean;
  focused: boolean;
  onSave: () => void;
  onDirections: () => void;
  cardRef: (el: HTMLElement | null) => void;
  /** The line under the description, when the caller words it itself (saved places keep their price as text). */
  facts?: string;
}

export const PlaceCard: React.FC<PlaceProps> = ({ place, saved, focused, onSave, onDirections, cardRef, facts: worded, ...trip }) => {
  const facts = worded ?? [place.time, placePrice(place.cost)].filter(Boolean).join(' · ');
  return (
    <article ref={cardRef} className="d-ex-card" data-focus={focused || undefined} aria-label={place.title}>
      <div className="d-ex-media">
        <Photo url={place.photos?.[0]} name={place.title} />
        <p className="d-ex-chips">
          {place.category && <span className="d-ex-chip">{place.category}</span>}
          {place.duration && <span className="d-ex-chip">{place.duration}</span>}
        </p>
        <ImageCredit source={place.photoSource} credit={place.photoCredit} creditUrl={place.photoCreditUrl} className="d-ex-credit" />
      </div>
      <div className="d-ex-body">
        <h3 className="d-ex-name">{place.title}</h3>
        {place.location && <p className="d-ex-area"><MapPin className="size-3.5 shrink-0" aria-hidden="true" /><span>{place.location}</span></p>}
        {place.description && <p className="d-ex-desc">{place.description}</p>}
        {facts && <p className="d-ex-facts">{facts}</p>}
        <div className="d-ex-actions">
          <AddAction {...trip} title={place.title} />
          <button type="button" className="d-ex-icon" onClick={onDirections} aria-label={`Directions to ${place.title}`} title="Directions in Google Maps">
            <Navigation className="size-4" aria-hidden="true" />
          </button>
          <button type="button" className="d-ex-icon" onClick={onSave} aria-pressed={saved} aria-label={`Save ${place.title}`} title={saved ? 'Saved' : 'Save place'}>
            <Bookmark className={`size-4 ${saved ? 'fill-current' : ''}`} aria-hidden="true" />
          </button>
        </div>
      </div>
    </article>
  );
};

export const EventCard: React.FC<TripAction & { event: EventItem }> = ({ event, ...trip }) => {
  const date = eventDate(event.date);
  const facts = [event.time, eventPrice(event.price)].filter(Boolean).join(' · ');
  // An event without a known venue can't be judged against the trip area: say so instead of leaving a gap.
  const unplaced = !event.coordinates && !trip.add.canAdd && trip.add.addedDay === undefined;
  const add = unplaced ? { ...trip.add, hint: "Venue not on the map, so it can't be added" } : trip.add;
  const hasAction = add.canAdd || add.addedDay !== undefined || !trip.hasTrip || Boolean(add.hint);
  return (
    <article className="d-ex-card" aria-label={event.title}>
      <div className="d-ex-media">
        <Photo url={event.image} name={event.title} />
        <p className="d-ex-chips">
          {(event.category || event.tag) && <span className="d-ex-chip">{event.category || event.tag}</span>}
          {date && <span className="d-ex-chip d-ex-date">{date}</span>}
        </p>
        <ImageCredit source={event.photoSource} credit={event.photoCredit} creditUrl={event.photoCreditUrl} className="d-ex-credit" />
      </div>
      <div className="d-ex-body">
        <h3 className="d-ex-name">{event.title}</h3>
        {event.location && <p className="d-ex-area"><MapPin className="size-3.5 shrink-0" aria-hidden="true" /><span>{event.location}</span></p>}
        {event.description && <p className="d-ex-desc">{event.description}</p>}
        {facts && <p className="d-ex-facts">{facts}</p>}
        {hasAction && <div className="d-ex-actions"><AddAction {...trip} add={add} title={event.title} /></div>}
      </div>
    </article>
  );
};
