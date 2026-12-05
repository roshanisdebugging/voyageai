import React, { useEffect, useState, useRef, useMemo } from 'react';
import { Calendar, MapPin, Plus, Check, Loader2, Clock, AlertCircle, Bookmark } from 'lucide-react';
import { getApiBaseUrl, DEFAULT_FETCH_OPTIONS, getAuthHeaders, fetchWithAuth } from '../../config/apiConfig';
import { MONTHS, formatDateRange, parseISODate, tripStatus } from './tripDates';
import { isMockPayload } from '../../utils/mockIndicator';
import { MockCardAlert } from '../common/MockCardAlert';
import { AddToItineraryModal, type ItineraryDayOption } from '../itinerary/AddToItineraryModal';
import { useTrip } from '../../features/trip/TripContext';
import { useCanAddToTrip } from '../../features/trip/useCanAddToTrip';
import { coordsFromPair } from '../../features/trip/tripArea';
import { useSavedPlaceToggle } from '../places/useSavedPlaceToggle';
import { placeKey, stopIdFor } from '../../features/trip/placeKey';
import { knownAmount, priceText, PRICE_UNLISTED } from '../../utils/price';

interface Activity {
  id: string;
  title: string;
  location: string;
  tag: string;
  cost: number;
  duration?: string;
  category?: string;
  description?: string;
  coordinates?: [number, number];
  photos?: string[];
}

interface UpcomingEvent {
  id: string;
  title: string;
  date: string;
  location: string;
  price: number;
  tag?: string;
  category?: string;
  description?: string;
  time?: string;
  coordinates?: [number, number];
  image?: string;
}

interface SpotlightData {
  destination: string;
  overview: string;
  activities: Activity[];
  events: UpcomingEvent[];
  region: string;
}

type AddState = 'idle' | 'adding' | 'added' | 'failed';

const FOCUS =
  'focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[var(--color-primary)]';

const AddButton: React.FC<{ title: string; state: AddState; onClick: () => void }> = ({ title, state, onClick }) => {
  const styles: Record<AddState, string> = {
    idle: 'border border-[var(--color-primary)] text-[var(--color-primary)] hover:bg-[var(--color-surface-elevated)]',
    adding: 'border border-[var(--color-primary)] text-[var(--color-primary)]',
    added: 'border border-[var(--color-primary)] bg-[#355F58] dark:bg-[var(--color-primary)] text-white dark:text-zinc-950',
    failed: 'border border-[#B42318] text-[#B42318] hover:bg-[#FEF3F2] dark:border-rose-400 dark:text-rose-300 dark:hover:bg-rose-950',
  };

  return (
    <button
      type="button"
      disabled={state === 'added' || state === 'adding'}
      onClick={onClick}
      aria-label={
        state === 'added'
          ? `${title} added to itinerary`
          : state === 'failed'
            ? `Couldn't add ${title}. Try again`
            : `Add ${title} to itinerary`
      }
      className={`min-h-[44px] shrink-0 px-3.5 rounded-xl text-xs font-bold flex items-center justify-center gap-1.5 transition-colors press-scale ${styles[state]} ${FOCUS}`}
    >
      {state === 'adding' ? (
        <Loader2 className="w-4 h-4 animate-spin motion-reduce:animate-none" aria-hidden="true" />
      ) : state === 'added' ? (
        <>
          <Check className="w-4 h-4" aria-hidden="true" /> Added
        </>
      ) : state === 'failed' ? (
        <>Try again</>
      ) : (
        <>
          <Plus className="w-4 h-4" aria-hidden="true" /> Add
        </>
      )}
    </button>
  );
};

/** compact: icon only (when the Add button shares the row). */
const SaveButton: React.FC<{ title: string; saved: boolean; compact?: boolean; onClick: () => void }> = ({ title, saved, compact, onClick }) => (
  <button
    type="button"
    onClick={onClick}
    aria-label={saved ? `Remove ${title} from saved places` : `Save ${title}`}
    aria-pressed={saved}
    className={`min-h-[44px] min-w-[44px] shrink-0 px-3 rounded-xl text-xs font-bold flex items-center justify-center gap-1.5 transition-colors press-scale border ${
      saved
        ? 'border-[var(--color-primary)] bg-[var(--color-surface-elevated)] text-[var(--color-primary)]'
        : 'border-[var(--color-border)] text-[var(--color-text-secondary)] hover:text-[var(--color-text-primary)]'
    } ${FOCUS}`}
  >
    <Bookmark className={`w-4 h-4 ${saved ? 'fill-current' : ''}`} aria-hidden="true" />
    {!compact && (saved ? 'Saved' : 'Save')}
  </button>
);

const spotlightCache = new Map<string, SpotlightData>();

export const TripSpotlightBanner: React.FC<{
  destination?: string;
  startDate?: string;
  endDate?: string;
  /** Pre-formatted fallback, shown only when startDate can't be read. */
  dates?: string;
  isLocalMode?: boolean;
  latitude?: number;
  longitude?: number;
  /** "panel" (phone): destination panel with a swipe row. "grid" (desktop Home, which has its own hero): all cards. */
  layout?: 'panel' | 'grid';
}> = ({ destination, startDate, endDate, dates, isLocalMode = false, latitude, longitude, layout = 'panel' }) => {
  const grid = layout === 'grid';
  // Quantize coordinates to ~10km (0.1 deg) so continuous GPS ticks never trigger re-fetching
  const coarseLat = latitude !== undefined ? Number(latitude.toFixed(1)) : undefined;
  const coarseLng = longitude !== undefined ? Number(longitude.toFixed(1)) : undefined;
  const cleanDest = destination?.trim();
  const hasTarget = Boolean(cleanDest || (coarseLat !== undefined && coarseLng !== undefined));

  const fetchKey = cleanDest
    ? `dest:${cleanDest.toLowerCase()}`
    : (coarseLat !== undefined && coarseLng !== undefined ? `geo:${coarseLat}_${coarseLng}` : '');

  const { currentTrip, currentItinerary, refetchItinerary } = useTrip();
  const addToTrip = useCanAddToTrip(); // "Add" only for places in the open trip's area; "Save" always
  const savedToggle = useSavedPlaceToggle();

  const [data, setData] = useState<SpotlightData | null>(() => {
    return fetchKey ? spotlightCache.get(fetchKey) || null : null;
  });
  const [loading, setLoading] = useState<boolean>(Boolean(hasTarget && !data));
  const [addingId, setAddingId] = useState<string | null>(null);
  const [failedId, setFailedId] = useState<string | null>(null);
  const [addedIds, setAddedIds] = useState<Record<string, boolean>>({});
  const [expanded, setExpanded] = useState(false);

  // Modal State
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [selectedItemForModal, setSelectedItemForModal] = useState<(Activity | UpcomingEvent) | null>(null);
  const [selectedItemType, setSelectedItemType] = useState<'activity' | 'event'>('activity');
  const [isSubmittingModal, setIsSubmittingModal] = useState(false);
  const [feedbackToast, setFeedbackToast] = useState<{ type: 'success' | 'error'; message: string } | null>(null);

  const modalDays: ItineraryDayOption[] = useMemo(() => {
    if (currentItinerary?.days && currentItinerary.days.length > 0) {
      return currentItinerary.days.map((d) => ({
        id: d.id,
        dayNumber: d.dayNumber,
        title: d.title || `Day ${d.dayNumber}`,
      }));
    }
    const totalDays = currentTrip?.totalDays || 3;
    return Array.from({ length: Math.max(totalDays, 1) }, (_, i) => ({
      id: `day_${i + 1}`,
      dayNumber: i + 1,
      title: `Day ${i + 1} Highlights`,
    }));
  }, [currentItinerary, currentTrip]);

  const lastFetchedKeyRef = useRef<string>('');

  useEffect(() => {
    if (!hasTarget || !fetchKey) {
      setLoading(false);
      return;
    }

    if (fetchKey === lastFetchedKeyRef.current && data) {
      return;
    }

    if (spotlightCache.has(fetchKey)) {
      setData(spotlightCache.get(fetchKey)!);
      setLoading(false);
      lastFetchedKeyRef.current = fetchKey;
      return;
    }

    let isMounted = true;
    if (!data) {
      setLoading(true);
    }

    const baseUrl = getApiBaseUrl();
    const queryParams: string[] = [];

    if (latitude !== undefined && longitude !== undefined) {
      queryParams.push(`lat=${latitude}&lng=${longitude}`);
    }

    if (cleanDest) {
      queryParams.push(`destination=${encodeURIComponent(cleanDest)}`);
    }

    const endpoint = queryParams.length > 0
      ? `${baseUrl}/api/trips/highlights?${queryParams.join('&')}`
      : `${baseUrl}/api/trips/highlights`;

    fetch(endpoint, { ...DEFAULT_FETCH_OPTIONS })
      .then((res) => {
        if (!res.ok) {
          throw new Error(`Highlights API failed with status ${res.status}`);
        }
        return res.json();
      })
      .then((json: SpotlightData) => {
        if (isMounted) {
          spotlightCache.set(fetchKey, json);
          lastFetchedKeyRef.current = fetchKey;
          setData(json);
        }
      })
      .catch((err) => {
        console.error('❌ Error loading spotlight:', err);
      })
      .finally(() => {
        if (isMounted) {
          setLoading(false);
        }
      });

    return () => {
      isMounted = false;
    };
  }, [fetchKey, cleanDest, latitude, longitude]);

  // Cards are known by destination + ID: the AI numbers places "act_1", "act_2"… for every destination.
  const keyOf = (item: { id: string; title: string }) => placeKey(data?.destination || destination, item.id, item.title);

  const handleOpenAddModal = (item: Activity | UpcomingEvent, itemType: 'activity' | 'event') => {
    setSelectedItemForModal(item);
    setSelectedItemType(itemType);
    setIsModalOpen(true);
  };

  const handleConfirmAddToItinerary = async (dayId: string, timeSlot: string) => {
    if (!selectedItemForModal) return;
    setIsSubmittingModal(true);
    const key = keyOf(selectedItemForModal);
    setAddingId(selectedItemForModal.id);
    setFailedId(null);

    const targetDay = modalDays.find((d) => d.id === dayId);
    const dayNumber = targetDay?.dayNumber || 1;
    const amount = knownAmount('cost' in selectedItemForModal ? selectedItemForModal.cost : selectedItemForModal.price);
    const loc = 'location' in selectedItemForModal ? selectedItemForModal.location : (data?.destination || destination || 'Local Area');

    const payload = {
      trip_id: currentTrip?.id || '', // no trip open: the server refuses ("No trip is open"), never guesses one
      destination: data?.destination || destination || currentTrip?.destination?.name || 'Curated Trip',
      item_id: stopIdFor(key, currentTrip?.id || ''),
      day_id: dayId,
      day_number: dayNumber,
      time_slot: timeSlot,
      title: selectedItemForModal.title,
      location: loc,
      location_name: loc,
      ...coordsFromPair(selectedItemForModal.coordinates),
      tag: ('tag' in selectedItemForModal && selectedItemForModal.tag) ? selectedItemForModal.tag : (selectedItemType === 'event' ? 'EVENT' : 'SIGHTSEEING'),
      price: amount === null ? PRICE_UNLISTED : String(amount),
      estimated_cost_inr: amount ?? undefined,
      activity_type: ('tag' in selectedItemForModal && selectedItemForModal.tag) ? selectedItemForModal.tag : (selectedItemType === 'event' ? 'event' : 'spotlight'),
      is_confirmed: true,
    };

    const baseUrl = getApiBaseUrl();
    try {
      const res = await fetchWithAuth(`${baseUrl}/api/trips/itinerary/add`, {
        ...DEFAULT_FETCH_OPTIONS,
        method: 'POST',
        headers: {
          ...DEFAULT_FETCH_OPTIONS.headers,
          ...getAuthHeaders(),
        },
        body: JSON.stringify(payload),
      });

      if (!res.ok) {
        let detail = `Server responded with status ${res.status}`;
        try {
          const errJson = await res.json();
          if (errJson.detail) detail = errJson.detail;
          else if (errJson.message) detail = errJson.message;
        } catch (_) {}
        throw new Error(detail);
      }

      setAddedIds((prev) => ({ ...prev, [`${currentTrip?.id}|${key}`]: true }));
      setIsModalOpen(false);
      setFeedbackToast({
        type: 'success',
        message: `Added "${selectedItemForModal.title}" to Day ${dayNumber} (${timeSlot})!`,
      });
      setTimeout(() => setFeedbackToast(null), 3500);

      // Revalidate itinerary cache & state without full page reload
      if (refetchItinerary) {
        await refetchItinerary(currentTrip?.id);
      }
    } catch (err: any) {
      console.error('❌ Failed to add to itinerary:', err);
      setFailedId(selectedItemForModal.id);
      setFeedbackToast({
        type: 'error',
        message: err.message || 'Failed to add activity. Please try again.',
      });
      setTimeout(() => setFeedbackToast(null), 4000);
    } finally {
      setIsSubmittingModal(false);
      setAddingId(null);
    }
  };

  const addFor = (item: Activity | UpcomingEvent) => {
    const add = addToTrip({ id: keyOf(item), legacyId: item.id, name: item.title, ...coordsFromPair(item.coordinates) });
    const added = Boolean(addedIds[`${currentTrip?.id}|${keyOf(item)}`]) || add.addedDay !== undefined;
    return { added, showAdd: add.canAdd || added, hint: added ? null : add.hint };
  };
  const stateFor = (id: string, added: boolean): AddState =>
    added ? 'added' : addingId === id ? 'adding' : failedId === id ? 'failed' : 'idle';

  if (!cleanDest && (latitude === undefined || longitude === undefined)) {
    return null; // Don't fetch default mock Kolkata/Goa highlights
  }

  const itemClass = grid ? 'min-w-0' : 'w-60 sm:w-64 shrink-0 snap-start';
  const cardClass = grid
    ? 'd-card d-lift h-full flex flex-col gap-3 p-5'
    : 'h-full flex flex-col gap-3 rounded-2xl bg-[var(--color-surface)] border border-[var(--color-border)] p-4 shadow-[0_2px_8px_rgba(31,37,34,0.06)]';
  const gridClass = 'grid list-none grid-cols-[repeat(auto-fill,minmax(15rem,1fr))] gap-4';

  if (loading && grid) {
    return (
      <div role="status" aria-label={`Loading highlights for ${destination || 'your location'}`} className={gridClass}>
        {[0, 1, 2].map((i) => <div key={i} className="d-skeleton h-44" />)}
      </div>
    );
  }

  if (loading) {
    return (
      <div role="status">
        <span className="sr-only">Loading highlights for {destination || 'your location'}</span>
        <div className="h-44 rounded-3xl bg-[#1F3B37]/90 animate-pulse motion-reduce:animate-none" />
        <div className="-mt-11 px-3 flex gap-3 overflow-hidden">
          {[0, 1].map((i) => (
            <div
              key={i}
              className="h-36 w-60 shrink-0 rounded-2xl bg-[var(--color-surface-elevated)] border border-[var(--color-border)] animate-pulse motion-reduce:animate-none"
            />
          ))}
        </div>
      </div>
    );
  }

  if (!data) return null;

  const activities = data.activities || [];
  const events = data.events || [];

  if (activities.length === 0 && events.length === 0) return null;

  const dateLabel = formatDateRange(startDate, endDate) ?? dates ?? null;
  const status = tripStatus(startDate, endDate);

  return (
    <section aria-label={`Highlights for ${data.destination}`} className={`w-full max-w-full ${grid ? 'space-y-4' : ''}`}>
      {grid ? (
        <div>
          <h2 className="text-lg font-extrabold leading-6 text-[var(--color-text-primary)]">{isLocalMode ? 'Local highlights' : `Highlights in ${data.destination}`}</h2>
          {data.overview && <p className="mt-1 max-w-3xl text-sm leading-5 text-[var(--color-text-secondary)] line-clamp-1" title={data.overview}>{data.overview}</p>}
        </div>
      ) : (
      <div className="relative overflow-hidden rounded-3xl bg-[#1F3B37] text-white px-5 pt-5 pb-16">
        <svg
          aria-hidden="true"
          viewBox="0 0 200 200"
          fill="none"
          stroke="currentColor"
          strokeWidth="1"
          className="pointer-events-none absolute -right-20 -top-20 h-72 w-72 text-white/10"
        >
          <circle cx="100" cy="100" r="28" />
          <circle cx="100" cy="100" r="52" />
          <circle cx="100" cy="100" r="76" />
          <circle cx="100" cy="100" r="100" />
        </svg>

        <div className="relative flex items-start justify-between gap-3">
          <p className="text-sm font-medium text-[#A9C4BE]">{isLocalMode ? 'Local highlights' : 'Active itinerary'}</p>
          {status && (
            <span className="shrink-0 rounded-full bg-white/10 px-3 py-1 text-xs font-semibold">{status}</span>
          )}
        </div>

        <h2 className="relative mt-2 text-4xl font-extrabold leading-none tracking-tight">{data.destination}</h2>

        {dateLabel && (
          <p className="relative mt-3 flex items-center gap-1.5 text-sm font-medium text-[#CFE1DC]">
            <Calendar className="w-4 h-4" aria-hidden="true" />
            {dateLabel}
          </p>
        )}

        {data.overview && (
          <div className="relative mt-3 max-w-prose">
            <p className={`text-sm leading-relaxed text-[#BFD3CE] ${expanded ? '' : 'line-clamp-2'}`}>{data.overview}</p>
            {data.overview.length > 110 && (
              <button
                type="button"
                onClick={() => setExpanded((v) => !v)}
                aria-expanded={expanded}
                className="mt-1 py-1.5 text-xs font-semibold text-white underline underline-offset-4 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-white"
              >
                {expanded ? 'Show less' : 'Read more'}
              </button>
            )}
          </div>
        )}
      </div>
      )}

      {/* Phone: the highlights sit on the panel's lower edge */}
      <ul data-highlights-grid={grid || undefined} className={grid ? gridClass : 'relative -mt-11 flex list-none gap-3 overflow-x-auto px-3 pb-2 scroll-px-3 snap-x snap-mandatory scrollbar-none'}>
        {activities.map((act) => {
          if (isMockPayload(act)) {
            return (
              <li key={act.id} className={itemClass}>
                <MockCardAlert
                  title={act.title}
                  location={act.location}
                  className="h-full"
                />
              </li>
            );
          }

          const add = addFor(act);
          return (
            <li key={act.id} className={itemClass}>
              <article className={cardClass}>
                <div>
                  <p className="text-xs font-semibold text-[var(--color-primary)] truncate">{act.tag || 'Must visit'}</p>
                  <h3 className="mt-1 min-h-[2.75rem] text-base font-bold leading-snug text-[var(--color-text-primary)] line-clamp-2">
                    {act.title}
                  </h3>
                </div>

                <p className="flex items-center gap-1.5 text-xs text-[var(--color-text-secondary)]">
                  <MapPin className="w-3.5 h-3.5 shrink-0" aria-hidden="true" />
                  <span className="line-clamp-1">{act.location}</span>
                </p>

                {add.hint && <p className="text-[11px] text-[var(--color-text-secondary)]">{add.hint}</p>}
                <div className="mt-auto flex items-end justify-between gap-2 border-t border-[var(--color-border)] pt-3">
                  <div>
                    <p className="text-sm font-bold text-[var(--color-text-primary)]">{priceText(act.cost)}</p>
                    {act.duration && (
                      <p className="mt-0.5 flex items-center gap-1 text-xs text-[var(--color-text-secondary)]">
                        <Clock className="w-3 h-3 shrink-0" aria-hidden="true" />
                        {act.duration}
                      </p>
                    )}
                  </div>
                  <div className="flex items-center gap-2">
                    <SaveButton
                      title={act.title}
                      saved={savedToggle.isSaved({ place_id: keyOf(act), title: act.title, legacyId: act.id })}
                      compact={add.showAdd}
                      onClick={() => savedToggle.toggle({
                        place_id: keyOf(act),
                        legacyId: act.id,
                        title: act.title,
                        category: act.category || act.tag,
                        location_name: act.location,
                        location: act.location,
                        coordinates: act.coordinates,
                        cost_text: act.cost ? `₹${act.cost}` : undefined,
                        duration_text: act.duration,
                        description: act.description,
                      })}
                    />
                    {add.showAdd && (
                      <AddButton
                        title={act.title}
                        state={stateFor(act.id, add.added)}
                        onClick={() => handleOpenAddModal(act, 'activity')}
                      />
                    )}
                  </div>
                </div>
              </article>
            </li>
          );
        })}

        {events.map((evt) => {
          if (isMockPayload(evt)) {
            return (
              <li key={evt.id} className={itemClass}>
                <MockCardAlert
                  title={evt.title}
                  location={evt.location}
                  className="h-full"
                />
              </li>
            );
          }

          const add = addFor(evt);
          const when = parseISODate(evt.date);
          return (
            <li key={evt.id} className={itemClass}>
              <article className={cardClass}>
                <div className="flex items-start gap-3">
                  {when && (
                    <div
                      aria-hidden="true"
                      className="shrink-0 w-11 rounded-lg bg-[#FBF3DF] dark:bg-amber-950 py-1.5 text-center text-[#5A4210] dark:text-amber-200"
                    >
                      <div className="text-[11px] font-semibold leading-none">{MONTHS[when.getMonth()]}</div>
                      <div className="mt-1 text-lg font-bold leading-none">{when.getDate()}</div>
                    </div>
                  )}
                  <div className="min-w-0">
                    <p className="text-xs font-semibold text-[#8A5A00] dark:text-amber-300">Event</p>
                    <h3 className="mt-1 text-base font-bold leading-snug text-[var(--color-text-primary)] line-clamp-2">
                      {when && <span className="sr-only">{evt.date}: </span>}
                      {evt.title}
                    </h3>
                  </div>
                </div>

                <div className="space-y-1 text-xs text-[var(--color-text-secondary)]">
                  {!when && evt.date && (
                    <p className="flex items-center gap-1.5">
                      <Calendar className="w-3.5 h-3.5 shrink-0" aria-hidden="true" />
                      {evt.date}
                    </p>
                  )}
                  {evt.time && (
                    <p className="flex items-center gap-1.5">
                      <Clock className="w-3.5 h-3.5 shrink-0" aria-hidden="true" />
                      {evt.time}
                    </p>
                  )}
                  <p className="flex items-center gap-1.5">
                    <MapPin className="w-3.5 h-3.5 shrink-0" aria-hidden="true" />
                    <span className="line-clamp-1">{evt.location}</span>
                  </p>
                </div>

                {add.hint && <p className="text-[11px] text-[var(--color-text-secondary)]">{add.hint}</p>}
                <div className="mt-auto flex items-center justify-between gap-2 border-t border-[var(--color-border)] pt-3">
                  <p className="text-sm font-bold text-[var(--color-text-primary)]">{priceText(evt.price)}</p>
                  {add.showAdd && (
                    <AddButton
                      title={evt.title}
                      state={stateFor(evt.id, add.added)}
                      onClick={() => handleOpenAddModal(evt, 'event')}
                    />
                  )}
                </div>
              </article>
            </li>
          );
        })}
      </ul>

      {/* Floating Feedback Toast Notification */}
      {feedbackToast && (
        <div
          role="alert"
          className={`fixed bottom-6 left-1/2 -translate-x-1/2 z-[10000] px-4 py-2.5 rounded-2xl text-xs font-black flex items-center gap-2 shadow-2xl animate-bounce ${
            feedbackToast.type === 'success'
              ? 'bg-emerald-500 text-slate-950 shadow-emerald-500/25'
              : 'bg-rose-500 text-white shadow-rose-500/25'
          }`}
        >
          {feedbackToast.type === 'success' ? (
            <Check className="w-4 h-4 stroke-[3]" />
          ) : (
            <AlertCircle className="w-4 h-4" />
          )}
          <span>{feedbackToast.message}</span>
        </div>
      )}

      {/* Add To Itinerary Day/Time Selection Modal */}
      <AddToItineraryModal
        isOpen={isModalOpen}
        onClose={() => {
          if (!isSubmittingModal) {
            setIsModalOpen(false);
            setSelectedItemForModal(null);
          }
        }}
        onConfirm={handleConfirmAddToItinerary}
        itemTitle={selectedItemForModal?.title || ''}
        days={modalDays}
        isSubmitting={isSubmittingModal}
        category={selectedItemForModal?.tag || selectedItemForModal?.category || (selectedItemType === 'event' ? 'Event' : 'Activity')}
        location={'location' in (selectedItemForModal || {}) ? (selectedItemForModal as any).location : ''}
        price={'cost' in (selectedItemForModal || {}) ? (selectedItemForModal as any).cost : (selectedItemForModal as any)?.price}
      />
    </section>
  );
};
