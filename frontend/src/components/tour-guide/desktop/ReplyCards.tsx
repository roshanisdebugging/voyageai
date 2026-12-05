import React from 'react';
import { Check, Loader2, Star } from 'lucide-react';
import { GoogleMapsAttribution } from '../../common/GoogleMapsAttribution';
import type { GuidePlace } from '../../../services/guideStream';
import type { AddToTripState } from '../../../features/trip/useCanAddToTrip';
import { priceText } from '../../../utils/price';
import { directionsUrl, placeDistanceLabel, placeRating, telHref } from '../guidePlaces';
import type { ActionCardData } from '../TourGuidePage';
import { openState } from './chatModel';

/** Real places from Google under a reply: two to a row where there is room. Unknown values are left out, never guessed. */
export const PlaceGrid: React.FC<{ places: GuidePlace[]; emergency?: boolean; onShowOnMap: (p: GuidePlace) => void }> = ({ places, emergency, onShowOnMap }) => {
  if (!emergency && places.length === 0) return null;
  return (
    <div className="d-gp">
      {emergency && (
        <div className="d-gp-emergency" role="region" aria-label="Emergency numbers">
          <span>Emergency?</span>
          <a href="tel:112">Call 112</a>
          <span aria-hidden="true">·</span>
          <a href="tel:108">Ambulance 108</a>
        </div>
      )}
      {places.length > 0 && (
        <>
          <ul aria-label="Nearby places">
            {places.map((p, i) => {
              const distance = placeDistanceLabel(p.distance_m);
              const rating = placeRating(p);
              const status = openState(p.open_now);
              return (
                <li key={`${p.name}-${i}`} className="d-gp-card">
                  <h4 title={p.address ? `${p.name} · ${p.address}` : p.name}>{p.name}</h4>
                  {(distance || rating) && (
                    <p className="d-gp-meta">
                      {distance && <span>{distance}</span>}
                      {rating && <span><Star className="size-3 fill-current" aria-hidden="true" />{rating.text}</span>}
                      {rating?.few && <span>Few reviews</span>}
                    </p>
                  )}
                  <p className="d-gp-status" data-tone={status.tone}>{status.text}</p>
                  <div className="d-gp-actions">
                    <a href={directionsUrl(p)} target="_blank" rel="noopener noreferrer">Directions</a>
                    <button type="button" onClick={() => onShowOnMap(p)}>Show on map</button>
                    {p.phone && <a href={telHref(p.phone)}>Call</a>}
                  </div>
                </li>
              );
            })}
          </ul>
          <div className="flex justify-end"><GoogleMapsAttribution /></div>
        </>
      )}
    </div>
  );
};

export interface SuggestionCardState {
  add: AddToTripState | null;
  adding: boolean;
  justAdded: boolean;
}

/** The one place Jarvis suggests with a reply (the AI's card), with "Add to Day 1" in a trip. */
export const SuggestionCard: React.FC<{
  card: ActionCardData;
  state: SuggestionCardState;
  onAdd: () => void;
  onShowOnMap?: () => void;
}> = ({ card, state, onAdd, onShowOnMap }) => {
  const { add, adding, justAdded } = state;
  const added = justAdded || add?.addedDay !== undefined;
  return (
    <div className="d-gp">
      <div className="d-gp-card">
        <h4>{card.title}</h4>
        <p className="d-gp-meta">
          <span>{card.category || 'Sight'}</span>
          {card.location && <span>{card.location}</span>}
          {card.duration && <span>{card.duration}</span>}
          <span>{priceText(card.cost)}</span>
        </p>
        {card.heads_up && <p className="d-gp-headsup">Check before you go: {card.heads_up}</p>}
        {add?.hint && <p className="d-gp-meta">{add.hint}</p>}
        <div className="d-gp-actions">
          {add?.showAdd && (
            <button type="button" onClick={onAdd} disabled={adding || !add.canAdd || add.addedDay !== undefined}>
              {adding ? <Loader2 className="size-3.5 animate-spin motion-reduce:animate-none" aria-label="Adding" />
                : added ? <><Check className="size-3.5" aria-hidden="true" /> Added to Day {add.addedDay ?? 1}</>
                : 'Add to Day 1'}
            </button>
          )}
          <a href={`https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(card.title)}`} target="_blank" rel="noopener noreferrer">Open in Google Maps</a>
          {onShowOnMap && <button type="button" onClick={onShowOnMap}>Show on map</button>}
        </div>
      </div>
    </div>
  );
};
