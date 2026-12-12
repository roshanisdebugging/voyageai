import React from 'react';
import { Car, Check, CheckCircle2, Circle, MapPin, Navigation, Sparkles, Trash2 } from 'lucide-react';
import { useApp } from '../../../context/AppContext';
import { useDeviceLocation } from '../../../services/useDeviceLocation';
import { travelPlan } from '../../../services/deviceLocationLogic';
import type { ItineraryDay, PlanCardMeta, Trip } from '../../../features/trip/types';
import { MAX_LEGS_PER_DAY } from '../../map/mapLogic';
import { PlaceVerifyLabel } from '../PlaceVerifyLabel';
import { UnresolvedStopNote } from '../PlanCardInfo';
import { TravelFromHere } from '../TravelLeg';
import { stopCostText } from '../../../utils/price';
import { openAlternatives } from '../../../features/itinerary/swapAlternatives';
import { useRemoveActivity } from '../../../features/itinerary/useRemoveActivity';

interface Props {
  trip: Trip;
  day: ItineraryDay;
  planCard: PlanCardMeta | null;
  next: { id: string; label: string } | null;
  doneBusyId: string | null;
  onToggleDone: (activityId: string, title: string, done: boolean) => void;
}

/** One day as a line of stops: time on the left, a dot on the line, the stop in a card. */
export const Timeline: React.FC<Props> = ({ trip, day, planCard, next, doneBusyId, onToggleDone }) => {
  const { openCabModal, openInAppNavigation } = useApp();
  const { remove: removeStop, busyId: removeBusyId } = useRemoveActivity(trip.id);
  const location = useDeviceLocation(false); // the day's TravelOriginBar reads it
  const destName = trip.destination?.name || 'Trip Destination';
  return (
    <ol className="d-timeline d-rise" aria-label={`Day ${day.dayNumber} activities`}>
      {day.activities.map((act, idx) => {
        const done = Boolean(act.isDone);
        const isNext = next?.id === act.id;
        // Google route only for the first MAX_LEGS_PER_DAY activities with coordinates; the rest straight-line
        const coordRank = day.activities.slice(0, idx).filter((a) => a.latitude != null && a.longitude != null).length;
        const far = travelPlan(location, act).kind === 'far';
        const bookRide = (
          <button
            type="button"
            onClick={() => openCabModal(act.locationName || act.title)}
            className={far ? 'd-btn d-btn-faint ml-auto' : 'd-btn d-btn-plain'}
            data-far={far || undefined}
          >
            <Car className="size-4" aria-hidden="true" /> Book Ride
          </button>
        );
        return (
          <li key={act.id} className="d-stop" data-state={done ? 'done' : isNext ? 'next' : 'later'}>
            <p className="d-stop-time">{act.timeSlot || 'Flexible'}</p>
            <div className="d-stop-rail" aria-hidden="true"><span className="d-stop-dot">{done && <Check className="size-2.5 stroke-[4]" />}</span></div>
            <article aria-current={isNext ? 'step' : undefined} className="d-stop-card">
              <div className="flex items-start justify-between gap-4">
                <div className="min-w-0">
                  {/* "Done" is already said by the dot, the struck title and the button. */}
                  {(isNext || act.isConfirmed) && (
                    <p className="mb-2 flex flex-wrap items-center gap-2">
                      {isNext && <span className="d-pill d-pill-next">{next!.label}</span>}
                      {act.isConfirmed && <span className="d-pill d-pill-ok"><Check className="size-3 stroke-[3]" aria-hidden="true" /> Confirmed</span>}
                    </p>
                  )}
                  <h3 className="d-stop-title">{act.title}</h3>
                </div>
                <p className="shrink-0 text-right text-sm font-extrabold tabular-nums text-[var(--color-text-primary)]">
                  {stopCostText(act)}
                </p>
              </div>
              <p className="mt-1 flex items-center gap-1.5 text-xs font-medium text-[var(--color-text-secondary)]">
                <MapPin className="size-3.5 shrink-0" aria-hidden="true" />
                <span className="truncate">{act.locationName || destName}</span>
              </p>
              <div className="d-quiet-labels mt-1 flex flex-wrap items-center gap-x-3 gap-y-1">
                <UnresolvedStopNote meta={planCard} activityId={act.id} />
                <PlaceVerifyLabel status={act.verifyStatus} hasBaseArea={Boolean(trip.baseArea)} />
                {/* Travel time from the device's current location (never from the previous activity) */}
                <TravelFromHere dest={act} routeAllowed={coordRank < MAX_LEGS_PER_DAY} />
              </div>
              {act.description && !done && <p className="mt-2 max-w-[65ch] text-sm leading-5 text-[var(--color-text-secondary)]">{act.description}</p>}

              <div className="mt-4 flex flex-wrap items-center gap-1">
                <button
                  type="button"
                  disabled={!act.latitude || !act.longitude}
                  onClick={() => {
                    if (act.latitude && act.longitude) {
                      openInAppNavigation({ title: act.title, locationName: act.locationName || destName, coordinates: [act.latitude, act.longitude], dayNumber: day.dayNumber });
                    }
                  }}
                  className={`d-btn mr-1 ${done ? 'd-btn-soft' : 'd-btn-primary'}`}
                >
                  <Navigation className="size-4" aria-hidden="true" /> Directions
                </button>
                <button
                  type="button"
                  onClick={() => onToggleDone(act.id, act.title, done)}
                  disabled={doneBusyId === act.id}
                  aria-pressed={done}
                  aria-label={done ? `Mark ${act.title} as not done` : `Mark ${act.title} as done`}
                  className="d-btn d-btn-plain"
                >
                  {done ? <CheckCircle2 className="size-4" aria-hidden="true" /> : <Circle className="size-4" aria-hidden="true" />}
                  {done ? 'Done' : 'Mark done'}
                </button>
                {!far && bookRide}
                <button
                  type="button"
                  onClick={() => openAlternatives({ tripId: trip.id, slotId: act.id, title: act.title, dayNumber: day.dayNumber, destination: destName })}
                  className="d-btn d-btn-plain"
                  title="See alternatives"
                >
                  <Sparkles className="size-4" aria-hidden="true" /> Swap
                </button>
                <button
                  type="button"
                  onClick={() => removeStop(act.id)}
                  disabled={removeBusyId === act.id || done || Boolean(act.isConfirmed)}
                  aria-label={`Remove ${act.title} from this day`}
                  className="d-btn d-btn-plain disabled:opacity-40"
                  title={done || act.isConfirmed ? 'Done or confirmed stops stay in the plan' : 'Remove from this day'}
                >
                  <Trash2 className="size-4" aria-hidden="true" /> Remove
                </button>
                {/* Very far from the stop: a ride from here makes little sense, so it steps back to the end of the row. */}
                {far && bookRide}
              </div>
            </article>
          </li>
        );
      })}
    </ol>
  );
};
