import React, { useState } from 'react';
import { Archive, ArrowRight, Trash2 } from 'lucide-react';
import type { Trip } from '../../../features/trip/types';
import { resolveImageUrl } from '../../../utils/imageUtils';
import { pickImageSrc, tripCoverFrom } from '../../../utils/imageSources';
import { ImageCredit } from '../../common/ImageCredit';
import { formatDateRange } from '../../home/tripDates';
import { countdown, distinctTitle, statusChip, tripPhase } from '../tripsModel';

interface Props {
  trip: Trip;
  featured?: boolean;
  onOpen: () => void;
  onArchive: () => void;
  onDelete: () => void;
}

/** A trip as a photo card. The whole card opens it; archive and delete wait for hover or keyboard focus. */
export const TripCard: React.FC<Props> = ({ trip, featured, onOpen, onArchive, onDelete }) => {
  const cover = tripCoverFrom(trip);
  const resolved = resolveImageUrl(cover.url);
  const [failed, setFailed] = useState<string | null>(null);
  const src = pickImageSrc(resolved, failed);
  const place = trip.destination?.name || trip.title;
  const dates = formatDateRange(trip.startDate, trip.endDate);
  const when = countdown(trip);
  const title = distinctTitle(trip);
  const phase = tripPhase(trip);
  const travellers = (trip.adultsCount ?? 0) + (trip.childrenCount ?? 0) || trip.travelers?.length || 0;
  const facts = featured
    ? [dates, trip.totalDays ? `${trip.totalDays} ${trip.totalDays === 1 ? 'day' : 'days'}` : null, travellers ? `${travellers} ${travellers === 1 ? 'traveller' : 'travellers'}` : null, title]
    : [dates, title];
  const label = ['Open itinerary', [place, title, dates].filter(Boolean).join(', ')].join(': ');

  return (
    <article className="d-trip" data-featured={featured || undefined} data-phase={phase}>
      {src ? (
        <img className="d-trip-photo" src={src} alt="" loading={featured ? 'eager' : 'lazy'} decoding="async" onError={() => setFailed(src)} />
      ) : (
        <div className="d-trip-photo d-trip-blank" aria-hidden="true"><span>{place.trim().charAt(0).toUpperCase()}</span></div>
      )}
      <div className="d-trip-shade" aria-hidden="true" />

      <p className="d-trip-chips">
        <span className="d-trip-chip" data-phase={phase}>{statusChip(trip)}</span>
        {when && <span className="d-trip-chip d-trip-when">{when}</span>}
      </p>

      <div className="d-trip-text">
        <h2 className="d-trip-name">
          {featured ? place : <button type="button" className="d-trip-link" onClick={onOpen} aria-label={label}>{place}</button>}
        </h2>
        <p className="d-trip-meta">{facts.filter(Boolean).join(' · ')}</p>
        {featured && (
          <button type="button" className="d-trip-link d-trip-action" onClick={onOpen} aria-label={label}>
            Open itinerary <ArrowRight className="size-4" aria-hidden="true" />
          </button>
        )}
      </div>

      <div className="d-trip-tools">
        {trip.status !== 'ARCHIVED' && (
          <button type="button" className="d-trip-tool" onClick={onArchive} aria-label={`Archive ${place} trip`} data-tip="Archive">
            <Archive className="size-4" aria-hidden="true" />
          </button>
        )}
        <button type="button" className="d-trip-tool" data-danger onClick={onDelete} aria-label={`Delete ${place} trip`} data-tip="Delete">
          <Trash2 className="size-4" aria-hidden="true" />
        </button>
      </div>

      {src && <ImageCredit source={cover.source} credit={cover.credit} creditUrl={cover.creditUrl} className="d-trip-credit" />}
    </article>
  );
};
