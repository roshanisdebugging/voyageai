import React, { useState, useEffect, useRef } from 'react';
import { useToast } from '../common/UndoToast';
import { useNavigate } from 'react-router-dom';
import { useApp } from '../../context/AppContext';
import { useDiningKey } from '../../features/trip/useDiningKey';
import { useTrip } from '../../features/trip/TripContext';
import { useCanAddToTrip } from '../../features/trip/useCanAddToTrip';
import { coordsFromPair } from '../../features/trip/tripArea';
import { useHasActiveTrip } from '../../features/trip/useHasActiveTrip';
import { useNavigation } from '../../context/NavigationContext';
import { getApiBaseUrl, DEFAULT_FETCH_OPTIONS, getAuthHeaders, fetchWithAuth } from '../../config/apiConfig';
import {
  Compass, MapPin, Sparkles, Plus, Check, Calendar,
  Clock, Tag, Star, Navigation, Layers, Bookmark, AlertCircle
} from 'lucide-react';
import type { ActivityItem, EventItem } from '../../types';
import { AddToItineraryModal, type ItineraryDayOption } from '../itinerary/AddToItineraryModal';
import { sanitizeLocationName } from '../../utils/locationSanitizer';
import { isMockPayload } from '../../utils/mockIndicator';
import { MockCardAlert } from '../common/MockCardAlert';
import { SafeImage } from '../common/SafeImage';
import { ImageCredit } from '../common/ImageCredit';
import { useSavedPlaceToggle } from '../places/useSavedPlaceToggle';
import { placeKey, stopIdFor } from '../../features/trip/placeKey';
import { knownAmount, PRICE_UNLISTED } from '../../utils/price';
import { LocationNeeded } from '../common/LocationNeeded';
import { DESKTOP_QUERY, useMediaQuery } from '../../hooks/useMediaQuery';
import { CATEGORIES, eventDate, eventPrice, placePrice, placesIn } from './exploreModel';
import { ExploreDesktop } from './desktop/ExploreDesktop';

export const ExplorePage: React.FC = () => {
  const navigate = useNavigate();
  const { userLocationName, userLocation, requestGPSLocation } = useApp();
  const { currentTrip, currentItinerary, refetchItinerary } = useTrip();
  const dietKey = useDiningKey(currentTrip);
  const { navigateToMap, exploreFocusTarget, setExploreFocusTarget } = useNavigation();

  // The town the device is in; '' until it is known. There is no stand-in town.
  const liveCityName = sanitizeLocationName(userLocationName);
  const hasCoords = Boolean(userLocation?.[0] && userLocation?.[1]);
  const hasActiveTrip = useHasActiveTrip();
  const addToTrip = useCanAddToTrip();

  // Context switch state: 'gps' or 'trip'
  const [contextMode, setContextMode] = useState<'gps' | 'trip'>('gps');

  // Active Category filter
  const [activeCategory, setActiveCategory] = useState<string>('All');
  const { showToast } = useToast();

  // Spotlight Data fetched from backend or dynamic fallback
  const activeDestinationName = (contextMode === 'trip' && currentTrip?.destination?.name)
    ? currentTrip.destination.name
    : liveCityName;
  // Near me with no position and no town: ask for the location instead of guessing a place.
  const needsLocation = !activeDestinationName && !hasCoords;

  const [spotlightDestination, setSpotlightDestination] = useState<string>(activeDestinationName);
  const [spotlightOverview, setSpotlightOverview] = useState<string>('');
  const [spotlightActivities, setSpotlightActivities] = useState<ActivityItem[]>([]);
  const [spotlightEvents, setSpotlightEvents] = useState<EventItem[]>([]);
  const [isLoadingSpotlight, setIsLoadingSpotlight] = useState<boolean>(false);
  // Desktop tells a failed load from an empty one, and shows a skeleton until this very request has answered.
  const isDesktop = useMediaQuery(DESKTOP_QUERY);
  const [loadFailed, setLoadFailed] = useState(false);
  const [reload, setReload] = useState(0);
  const [loadedKey, setLoadedKey] = useState<string | null>(null);
  const requestKey = `${contextMode}|${activeDestinationName}|${hasCoords}|${reload}|${currentTrip?.id}|${dietKey}`;

  // Day picker modal state & added item day map
  const [selectedPlaceForModal, setSelectedPlaceForModal] = useState<any | null>(null);
  const [addedPlaces, setAddedPlaces] = useState<Map<string, number>>(new Map());

  // Cards are known by destination + ID: the AI numbers places "act_1", "act_2"… for every destination.
  const savedToggle = useSavedPlaceToggle();
  const keyOf = (item: { id: string; title: string }) => placeKey(spotlightDestination, item.id, item.title);
  const refOf = (item: ActivityItem) => ({ place_id: keyOf(item), title: item.title, legacyId: item.id });
  const isSavedPlace = (item: ActivityItem) => savedToggle.isSaved(refOf(item));
  const addStateFor = (item: ActivityItem | EventItem) =>
    addToTrip(
      { id: keyOf(item), legacyId: item.id, name: item.title, ...coordsFromPair(item.coordinates) },
      addedPlaces.get(`${currentTrip?.id}|${keyOf(item)}`),
    );

  const handleToggleSave = (item: ActivityItem) =>
    savedToggle.toggle({
      ...refOf(item),
      category: item.category,
      location_name: item.location,
      location: item.location,
      coordinates: item.coordinates,
      rating: item.rating,
      cost_text: item.cost ? `₹${item.cost}` : undefined,
      duration_text: item.duration,
      description: item.description,
    });

  const changeCategory = (cat: string) => {
    if (cat === activeCategory) return;
    const previous = activeCategory;
    setActiveCategory(cat);
    showToast({ message: `Showing ${cat}`, undo: () => setActiveCategory(previous) });
  };

  const handleNavigate = (item: ActivityItem) => {
    if (item.coordinates && item.coordinates.length === 2 && item.coordinates[0] !== 0) {
      const [lat, lng] = item.coordinates;
      window.open(`https://www.google.com/maps/dir/?api=1&destination=${lat},${lng}`, '_blank');
    } else {
      window.open(`https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(item.title + ' ' + item.location)}`, '_blank');
    }
  };

  // Highlight ref for deep-linked place
  const cardRefs = useRef<{ [key: string]: HTMLDivElement | null }>({});

  // 1. Fetch AI Destination Highlights from /api/trips/:destination/highlights
  useEffect(() => {
    let isMounted = true;
    const fetchHighlights = async () => {
      // Without a place or a position the server would pick a town of its own: don't ask.
      if (needsLocation) {
        setSpotlightDestination('');
        setSpotlightOverview('');
        setSpotlightActivities([]);
        setSpotlightEvents([]);
        setIsLoadingSpotlight(false);
        setLoadFailed(false);
        setLoadedKey(requestKey);
        return;
      }
      setIsLoadingSpotlight(true);
      const dest = activeDestinationName;

      const queryParams: string[] = [];
      if (contextMode === 'gps') {
        if (userLocation && userLocation[0] && userLocation[1]) {
          queryParams.push(`lat=${userLocation[0]}&lng=${userLocation[1]}`);
        }
        if (dest) {
          queryParams.push(`destination=${encodeURIComponent(dest)}`);
        }
      } else {
        if (dest) {
          queryParams.push(`destination=${encodeURIComponent(dest)}`);
        }
        if (currentTrip?.destination?.latitude && currentTrip?.destination?.longitude) {
          queryParams.push(`lat=${currentTrip.destination.latitude}&lng=${currentTrip.destination.longitude}`);
        }
      }

      const baseUrl = getApiBaseUrl();
      if (currentTrip?.id) queryParams.push(`trip_id=${encodeURIComponent(currentTrip.id)}`);
      const endpoint = `${baseUrl}/api/trips/highlights?${queryParams.join('&')}`;

      try {
        const res = await fetch(endpoint, {
          ...DEFAULT_FETCH_OPTIONS,
        });

        if (res.ok) {
          const json = await res.json();

          if (isMounted) {
            const fetchedActs = Array.isArray(json?.activities)
              ? json.activities
              : Array.isArray(json?.famous_activities)
                ? json.famous_activities
                : [];

            const fetchedEvts = Array.isArray(json?.events)
              ? json.events
              : Array.isArray(json?.upcoming_events)
                ? json.upcoming_events
                : [];

            setSpotlightDestination(json?.destination || dest);
            setSpotlightOverview(json?.overview || '');
            setSpotlightActivities(fetchedActs);
            setSpotlightEvents(fetchedEvts);
            setIsLoadingSpotlight(false);
            setLoadFailed(false);
            setLoadedKey(requestKey);
            return;
          }
        }
      } catch (err: any) {
        console.warn('[EXPLORE] Failed to fetch spotlight highlights:', err);
      }

      if (isMounted) {
        setSpotlightActivities([]);
        setSpotlightEvents([]);
        setIsLoadingSpotlight(false);
        setLoadFailed(true);
        setLoadedKey(requestKey);
      }
    };

    fetchHighlights();

    return () => {
      isMounted = false;
    };
  }, [activeDestinationName, contextMode, requestKey]);

  // 2. Handle deep link from Map mode
  useEffect(() => {
    if (exploreFocusTarget?.placeId) {
      if (exploreFocusTarget.category) {
        setActiveCategory(exploreFocusTarget.category);
      }
      const el = cardRefs.current[exploreFocusTarget.placeId];
      if (el) {
        el.scrollIntoView({ behavior: 'smooth', block: 'center' });
      }
      // Clear focus target after handling
      const timer = setTimeout(() => {
        setExploreFocusTarget(null);
      }, 2000);
      return () => clearTimeout(timer);
    }
  }, [exploreFocusTarget, setExploreFocusTarget]);

  const [isAddingToItinerary, setIsAddingToItinerary] = useState(false);
  const [exploreToast, setExploreToast] = useState<{ type: 'success' | 'error'; message: string } | null>(null);

  const modalDays: ItineraryDayOption[] = React.useMemo(() => {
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

  // Handle Add to Itinerary confirmation from modal
  const handleConfirmAddToItinerary = async (dayId: string, timeSlot: string) => {
    if (!selectedPlaceForModal) return;
    setIsAddingToItinerary(true);

    const targetDay = modalDays.find((d) => d.id === dayId);
    const dayNumber = targetDay?.dayNumber || 1;
    // Places carry "cost", events "price"; either may be unknown, and is then sent as unknown.
    const amount = knownAmount(selectedPlaceForModal.cost ?? selectedPlaceForModal.price);
    const key = keyOf(selectedPlaceForModal);
    const loc = selectedPlaceForModal.location || selectedPlaceForModal.address || activeDestinationName;

    const payload = {
      trip_id: currentTrip?.id || '', // no trip open: the server refuses ("No trip is open"), never guesses one
      destination: activeDestinationName,
      item_id: stopIdFor(key, currentTrip?.id || ''),
      day_id: dayId,
      day_number: dayNumber,
      time_slot: timeSlot,
      title: selectedPlaceForModal.title || selectedPlaceForModal.name,
      location: loc,
      location_name: loc,
      ...coordsFromPair(selectedPlaceForModal.coordinates),
      tag: selectedPlaceForModal.tag || selectedPlaceForModal.category || 'spotlight',
      price: amount === null ? PRICE_UNLISTED : String(amount),
      estimated_cost_inr: amount ?? undefined,
      activity_type: selectedPlaceForModal.item_type || 'spotlight',
      is_confirmed: true,
    };

    try {
      const baseUrl = getApiBaseUrl();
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
        let detail = `Failed to add item (Status: ${res.status})`;
        try {
          const errJson = await res.json();
          if (errJson.detail) detail = errJson.detail;
          else if (errJson.message) detail = errJson.message;
        } catch (_) {}
        throw new Error(detail);
      }

      setAddedPlaces((prev) => new Map(prev).set(`${currentTrip?.id}|${key}`, dayNumber));
      setSelectedPlaceForModal(null);
      setExploreToast({
        type: 'success',
        message: `Added "${payload.title}" to Day ${dayNumber} (${timeSlot})!`,
      });
      setTimeout(() => setExploreToast(null), 3500);

      if (refetchItinerary) {
        await refetchItinerary(currentTrip?.id || payload.trip_id);
      }
    } catch (err: any) {
      console.warn('[EXPLORE] Add to itinerary API error:', err);
      setExploreToast({
        type: 'error',
        message: err.message || 'Failed to add item to itinerary.',
      });
      setTimeout(() => setExploreToast(null), 4000);
    } finally {
      setIsAddingToItinerary(false);
    }
  };

  const filteredActivities = placesIn(spotlightActivities, activeCategory);

  const openMapMode = () => {
    const coords = userLocation || (currentTrip?.destination?.latitude && currentTrip?.destination?.longitude ? [currentTrip.destination.latitude, currentTrip.destination.longitude] as [number, number] : null);
    if (coords) {
      navigateToMap({
        id: 'user-live',
        name: liveCityName || 'Your location',
        coordinates: coords,
        zoom: 16
      });
    } else {
      navigateToMap();
    }
  };

  const overlays = (
    <>
      {/* Day Picker Bottom Sheet Modal */}
      <AddToItineraryModal
        isOpen={Boolean(selectedPlaceForModal)}
        onClose={() => {
          if (!isAddingToItinerary) setSelectedPlaceForModal(null);
        }}
        itemTitle={selectedPlaceForModal?.title || selectedPlaceForModal?.name || ''}
        days={modalDays}
        isSubmitting={isAddingToItinerary}
        onConfirm={handleConfirmAddToItinerary}
        category={selectedPlaceForModal?.tag || selectedPlaceForModal?.category}
        location={selectedPlaceForModal?.location || selectedPlaceForModal?.address}
        price={selectedPlaceForModal?.cost ?? selectedPlaceForModal?.price}
      />

      {/* Floating Feedback Toast Notification */}
      {exploreToast && (
        <div
          role="alert"
          className={`fixed bottom-6 left-1/2 -translate-x-1/2 z-[10000] px-4 py-2.5 rounded-2xl text-xs font-black flex items-center gap-2 shadow-2xl animate-bounce lg:bottom-auto lg:top-20 lg:animate-none ${
            exploreToast.type === 'success'
              ? 'bg-emerald-500 text-slate-950 shadow-emerald-500/25'
              : 'bg-rose-700 text-white dark:bg-rose-400 dark:text-zinc-950 shadow-rose-500/25'
          }`}
        >
          {exploreToast.type === 'success' ? (
            <Check className="w-4 h-4 stroke-[3]" />
          ) : (
            <AlertCircle className="w-4 h-4" />
          )}
          <span>{exploreToast.message}</span>
        </div>
      )}
    </>
  );

  if (isDesktop) {
    return (
      <ExploreDesktop
        mode={contextMode}
        onMode={setContextMode}
        nearName={liveCityName}
        trip={currentTrip}
        hasTrip={hasActiveTrip}
        destination={spotlightDestination || activeDestinationName}
        loading={isLoadingSpotlight || loadedKey !== requestKey}
        failed={loadFailed}
        onRetry={() => setReload((n) => n + 1)}
        overview={spotlightOverview}
        places={spotlightActivities}
        events={spotlightEvents}
        category={activeCategory}
        onCategory={changeCategory}
        addStateFor={addStateFor}
        onAdd={setSelectedPlaceForModal}
        isSaved={isSavedPlace}
        onSave={handleToggleSave}
        needsLocation={needsLocation}
        onLocate={requestGPSLocation}
        onDirections={handleNavigate}
        focusId={exploreFocusTarget?.placeId}
        cardRef={(id, el) => { cardRefs.current[id] = el as HTMLDivElement | null; }}
        onMapMode={openMapMode}
        onPlanTrip={() => navigate('/trips/new')}
        onMyTrips={() => navigate('/trips')}
        overlays={overlays}
      />
    );
  }

  return (
    <div className="mx-auto w-full min-w-0 max-w-xl space-y-5 bg-(--color-background) px-4 pb-28 text-(--color-text-primary) animate-fadeIn min-h-screen">

      {/* ── 1. Top Header ── */}
      <div className="space-y-3 pt-2 w-full max-w-full overflow-hidden">
        <div className="flex flex-wrap items-start justify-between gap-2">
          <div className="min-w-0 flex-1 basis-44">
            <h1 className="text-2xl font-bold text-(--color-text-primary) flex items-center gap-2 tracking-tight">
              <Compass className="w-6 h-6 text-(--color-primary) shrink-0" />
              Explore &amp; Discover
            </h1>
            <p className="text-xs font-medium text-(--color-text-secondary) mt-0.5">
              Curated experiences, AI spot highlights &amp; itinerary builder
            </p>
          </div>

          <button
            onClick={openMapMode}
            className="min-h-11 px-3.5 py-1.5 rounded-xl bg-(--color-surface) hover:bg-(--color-surface-elevated) border border-(--color-primary) text-(--color-primary) text-xs font-semibold flex items-center gap-1.5 shadow-sm transition-all press-scale shrink-0"
          >
            <Navigation className="w-3.5 h-3.5 fill-current" />
            Map Mode
          </button>
        </div>

        {/* ── 2. Context Switcher (Near Me vs Trip) ── */}
        <div className="p-1 rounded-2xl bg-(--color-surface-elevated) border border-(--color-border) flex gap-1 w-full max-w-full">
          <button
            onClick={() => setContextMode('gps')}
            aria-pressed={contextMode === 'gps' || !hasActiveTrip}
            className={`flex-1 min-w-0 min-h-11 py-2 px-3 rounded-xl text-xs font-semibold transition-all flex items-center justify-center gap-1.5 ${contextMode === 'gps' || !hasActiveTrip
                ? 'bg-(--color-primary) text-white dark:text-zinc-950 shadow-sm'
                : 'text-(--color-text-secondary) hover:text-(--color-text-primary)'
              }`}
          >
            <MapPin className="w-3.5 h-3.5 shrink-0" />
            <span className="truncate">{liveCityName ? `Near Me (${liveCityName})` : 'Near Me'}</span>
          </button>

          {hasActiveTrip ? (
            <button
              onClick={() => setContextMode('trip')}
              aria-pressed={contextMode === 'trip'}
              className={`flex-1 min-w-0 min-h-11 py-2 px-3 rounded-xl text-xs font-semibold transition-all flex items-center justify-center gap-1.5 ${contextMode === 'trip'
                  ? 'bg-(--color-primary) text-white dark:text-zinc-950 shadow-sm'
                  : 'text-(--color-text-secondary) hover:text-(--color-text-primary)'
                }`}
            >
              <Sparkles className="w-3.5 h-3.5 shrink-0" />
              <span className="truncate">Trip ({currentTrip?.destination?.name})</span>
            </button>
          ) : (
            <button
              onClick={() => navigate('/trips')}
              className="flex-1 min-w-0 min-h-11 py-2 px-3 rounded-xl text-xs font-semibold text-(--color-text-secondary) hover:text-(--color-text-primary) border border-dashed border-(--color-text-secondary) flex items-center justify-center gap-1.5"
            >
              <Plus className="w-3.5 h-3.5 shrink-0" />
              <span className="truncate">Plan a Trip</span>
            </button>
          )}
        </div>
      </div>

      {needsLocation ? <LocationNeeded onLocate={requestGPSLocation} /> : (
      <>
      <section aria-labelledby="explore-highlights" className="space-y-2">
        <div className="rounded-2xl bg-(--color-primary-glow) p-4">
          <p className="flex items-center gap-2 text-sm font-semibold text-(--color-primary)">
            <Sparkles className="size-4 shrink-0" /> AI Destination Spotlight
          </p>
          <p className="mt-1 break-words text-sm text-(--color-text-primary)">{spotlightOverview}</p>
        </div>
        <div className="rounded-2xl border border-(--color-border) bg-(--color-surface) p-4">
          <h2 id="explore-highlights" className="break-words text-lg font-semibold">
            {spotlightDestination} Highlights
          </h2>
          <div className="mt-2 flex flex-wrap gap-x-5 gap-y-2 text-xs font-medium text-(--color-text-secondary)">
            <span className="flex items-center gap-1.5">
              <Check className="size-4 text-(--color-primary)" /> {spotlightActivities.length} Top Places
            </span>
            {spotlightEvents.length > 0 && (
              <span className="flex items-center gap-1.5">
                <Calendar className="size-4 text-(--color-primary)" /> {spotlightEvents.length} Live Events
              </span>
            )}
          </div>
        </div>
      </section>

      {/* Category filters scroll independently of the page. */}
      <div role="group" aria-label="Activity category" className="flex min-w-0 max-w-full items-center gap-3 overflow-x-auto border-b border-(--color-border)">
        {CATEGORIES.map((cat) => {
          const isActive = activeCategory === cat;
          return (
            <button
              key={cat}
              onClick={() => changeCategory(cat)}
              aria-pressed={isActive}
              className={`relative min-h-11 shrink-0 px-1 text-xs font-semibold transition-colors focus-visible:outline-2 focus-visible:-outline-offset-2 focus-visible:outline-(--color-primary) ${isActive ? 'text-(--color-primary)' : 'text-(--color-text-secondary) hover:text-(--color-text-primary)'
                }`}
            >
              {cat}
              {isActive && (
                <span className="absolute left-0 right-0 bottom-0 h-0.5 bg-(--color-primary) rounded-full" />
              )}
            </button>
          );
        })}
      </div>

      {/* ── 4. Upcoming Events Carousel (Shown when 'All' or 'Events' selected) ── */}
      {(activeCategory === 'All' || activeCategory === 'Events') && spotlightEvents.length > 0 && (
        <div className="space-y-3 w-full max-w-full overflow-hidden">
          <div className="flex items-center justify-between">
            <h3 className="text-sm font-semibold text-(--color-text-primary) flex items-center gap-1.5">
              <Calendar className="w-4 h-4 text-(--color-primary) shrink-0" />
              Upcoming Events &amp; Festivals
            </h3>
            <span className="text-xs text-(--color-primary) font-semibold truncate">Live in {spotlightDestination}</span>
          </div>

          <div className="w-full max-w-full flex gap-4 overflow-x-auto no-scrollbar pb-2">
            {spotlightEvents.map((evt) => {
              const add = addStateFor(evt);
              return (
              <div
                key={evt.id}
                className="w-64 max-w-full shrink-0 rounded-2xl bg-(--color-surface) border border-(--color-border) overflow-hidden shadow-sm space-y-2 p-3"
              >
                <div className="h-32 rounded-xl overflow-hidden relative bg-(--color-surface-elevated)">
                  <SafeImage src={evt.image} alt={evt.title} category={evt.category} />
                  <ImageCredit source={evt.photoSource} credit={evt.photoCredit} creditUrl={evt.photoCreditUrl}
                    className="absolute bottom-1.5 right-1.5 max-w-[calc(100%-12px)]" />
                  <span className="absolute top-2 left-2 px-2 py-0.5 rounded-full bg-(--color-surface) text-[10px] font-semibold text-(--color-primary) border border-(--color-border)">
                    {evt.tag || evt.category}
                  </span>
                </div>
                <div>
                  <h4 className="text-xs font-semibold text-(--color-text-primary) line-clamp-1">{evt.title}</h4>
                  <p className="text-[11px] text-(--color-text-secondary) flex items-center gap-1 mt-0.5">
                    <Clock className="w-3 h-3 text-(--color-text-secondary)" /> {[eventDate(evt.date), evt.time].filter(Boolean).join(' • ')}
                  </p>
                  <p className="text-[11px] text-(--color-primary) font-semibold mt-1">{eventPrice(evt.price)}</p>
                  {contextMode === 'trip' && add.hint && <p className="text-[11px] text-(--color-text-secondary) mt-1">{add.hint}</p>}
                  {contextMode === 'trip' && add.showAdd && (
                    <button
                      type="button"
                      disabled={!add.canAdd}
                      onClick={() => setSelectedPlaceForModal(evt)}
                      className={`w-full mt-2 py-1.5 px-3 rounded-xl font-semibold text-xs flex items-center justify-center gap-1.5 transition-all press-scale ${
                        add.addedDay !== undefined
                          ? 'bg-(--color-primary-glow) text-(--color-primary) border border-(--color-primary)'
                          : 'bg-(--color-primary) hover:brightness-95 text-white dark:text-zinc-950 shadow-xs'
                      }`}
                    >
                      {add.addedDay !== undefined ? (
                        <>
                          <Check className="w-3.5 h-3.5 stroke-[3]" /> Added to Day {add.addedDay}
                        </>
                      ) : (
                        <>
                          <Plus className="w-3.5 h-3.5 stroke-[3]" />
                          <span>Add to Itinerary</span>
                        </>
                      )}
                    </button>
                  )}
                </div>
              </div>
              );
            })}
          </div>
        </div>
      )}

      {/* ── 5. Filtered Activity Cards List ── */}
      {activeCategory !== 'Events' && (
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="text-sm font-semibold text-(--color-text-primary) flex items-center gap-1.5">
              <Layers className="w-4 h-4 text-(--color-primary)" />
              Must-Visit Places &amp; Activities ({filteredActivities.length})
            </h3>
          </div>

          {isLoadingSpotlight ? (
            <div role="status" className="py-12 text-center text-xs font-medium text-(--color-text-secondary) animate-pulse">
              Loading AI-curated destination highlights...
            </div>
          ) : filteredActivities.length === 0 ? (
            <div className="py-12 text-center text-xs font-medium text-(--color-text-secondary) bg-(--color-surface-elevated) rounded-3xl border border-(--color-border) p-6">
              No active spotlights found in this immediate area. Expand your radius or search nearby hubs.
            </div>
          ) : (
            filteredActivities.map((act) => {
              if (isMockPayload(act)) {
                return (
                  <MockCardAlert
                    key={act.id}
                    title={act.title}
                    location={act.location}
                    headsUp={act.description || 'MOCK: Live data failed to fetch from backend'}
                  />
                );
              }

              const isFocusTarget = exploreFocusTarget?.placeId === act.id;
              const add = addStateFor(act);
              // Trip mode without Add: Save place takes its room.
              const wideSave = contextMode === 'trip' && hasActiveTrip && !add.showAdd;
              const isSaved = isSavedPlace(act);

              return (
                <div
                  key={act.id}
                  ref={(el) => { cardRefs.current[act.id] = el; }}
                  className={`group rounded-3xl overflow-hidden bg-(--color-surface) border transition-all duration-300 shadow-sm ${isFocusTarget
                      ? 'border-(--color-primary) ring-2 ring-(--color-primary)'
                      : 'border-(--color-border) hover:border-(--color-primary)'
                    }`}
                >
                  {/* Card Cover Image with Gradient Overlay */}
                  <div className="h-48 relative overflow-hidden bg-(--color-surface-elevated)">
                    <SafeImage
                      src={act.photos?.[0]}
                      alt={act.title}
                      category={act.category}
                      placeholderName=""
                      className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-500"
                    />
                    <div className="absolute inset-0 bg-gradient-to-t from-black via-black/65 to-transparent" />
                    <ImageCredit source={act.photoSource} credit={act.photoCredit} creditUrl={act.photoCreditUrl}
                      className="absolute top-12 right-3 max-w-[60%]" />

                    <div className="absolute inset-x-3 top-3 flex items-start justify-between gap-1">
                      {/* Tag Pill */}
                      <span className="min-w-0 px-3 py-1 rounded-full bg-(--color-surface) text-[11px] font-semibold text-(--color-primary) border border-(--color-border) flex items-center gap-1">
                        <Tag className="w-3 h-3" />
                        <span className="truncate">{act.tag || act.category}</span>
                      </span>

                      {/* Duration & Rating */}
                      <div className="flex shrink-0 items-center gap-1.5">
                        <span className="px-2.5 py-1 rounded-lg bg-(--color-surface) text-[11px] font-semibold text-(--color-text-secondary) border border-(--color-border) flex items-center gap-1">
                          <Clock className="w-3 h-3 text-(--color-text-secondary)" /> {act.duration}
                        </span>
                        {act.rating ? (
                          <span className="px-2.5 py-1 rounded-lg bg-(--color-surface) text-[11px] font-semibold text-amber-800 dark:text-amber-300 border border-(--color-border) flex items-center gap-1">
                            <Star className="w-3 h-3 fill-current" /> {act.rating}
                          </span>
                        ) : null}
                      </div>
                    </div>

                    {/* Title & Location Overlay */}
                    <div className="absolute bottom-3 left-3 right-3">
                      <h3 className="text-lg font-semibold text-white leading-tight drop-shadow-md">
                        {act.title}
                        {act.checkMenu && <span className="block text-xs font-normal">Diet unconfirmed · Check menu</span>}
                      </h3>
                      <p className="text-xs text-white mt-0.5 flex items-center gap-1">
                        <MapPin className="w-3.5 h-3.5 shrink-0" />
                        <span className="truncate">{act.location}</span>
                      </p>
                    </div>
                  </div>

                  {/* Card Content & Action CTAs */}
                  <div className="p-4 space-y-3">
                    <p className="text-xs text-(--color-text-secondary) line-clamp-2 leading-relaxed">
                      {act.description}
                    </p>

                    {contextMode === 'trip' && add.hint && <p className="text-[11px] text-(--color-text-secondary)">{add.hint}</p>}
                    <div className="flex flex-wrap items-center justify-between pt-3 border-t border-(--color-border) text-xs gap-2">
                      <span className="font-semibold text-(--color-primary)">
                        {placePrice(act.cost)}
                      </span>

                      <div className={`flex flex-wrap items-center gap-1.5 ${wideSave ? 'w-full' : ''}`}>
                        {/* 1. Navigate / Directions (Both Modes) */}
                        <button
                          onClick={() => handleNavigate(act)}
                          className="p-2 rounded-xl bg-(--color-surface-elevated) hover:bg-(--color-surface-elevated) text-(--color-text-secondary) hover:text-(--color-text-primary) border border-(--color-text-secondary) transition-all press-scale"
                          title="Get Directions in Google Maps"
                        >
                          <Navigation className="w-3.5 h-3.5 text-(--color-primary)" />
                        </button>

                        {/* 2. Save Place / Bookmark (Both Modes) */}
                        <button
                          onClick={() => handleToggleSave(act)}
                          className={`rounded-xl border transition-all press-scale ${wideSave ? 'flex-1 min-h-[44px] px-3 font-semibold text-xs flex items-center justify-center gap-1.5' : 'p-2'} ${isSaved
                              ? 'bg-(--color-primary-glow) text-(--color-primary) border-(--color-primary)'
                              : 'bg-(--color-surface-elevated) hover:bg-(--color-surface-elevated) text-(--color-text-secondary) hover:text-(--color-text-primary) border-(--color-border)'
                            }`}
                          aria-label="Save Place"
                          aria-pressed={isSaved}
                          title={isSaved ? 'Saved' : 'Save Place'}
                        >
                          <Bookmark className={`w-3.5 h-3.5 ${isSaved ? 'fill-current text-(--color-primary)' : ''}`} />
                          {wideSave && (isSaved ? 'Saved' : 'Save place')}
                        </button>

                        {/* 3. Add to Itinerary (only in trip mode, for places in the open trip's area) */}
                        {contextMode === 'trip' && add.showAdd && (
                          <button
                            disabled={!add.canAdd}
                            onClick={() => setSelectedPlaceForModal(act)}
                            className={`px-3 py-2 rounded-xl font-semibold text-xs flex items-center gap-1.5 transition-all press-scale ${add.addedDay !== undefined
                                ? 'bg-(--color-primary-glow) text-(--color-primary) border border-(--color-primary)'
                                : 'bg-(--color-primary) hover:brightness-95 text-white dark:text-zinc-950 shadow-sm'
                              }`}
                          >
                            {add.addedDay !== undefined ? (
                              <>
                                <Check className="w-3.5 h-3.5 stroke-[3]" /> Added to Day {add.addedDay}
                              </>
                            ) : (
                              <>
                                <Plus className="w-3.5 h-3.5 stroke-[3]" />
                                <span>Add to Itinerary</span>
                              </>
                            )}
                          </button>
                        )}
                      </div>
                    </div>
                  </div>
                </div>
              );
            })
          )}
        </div>
      )}

      </>
      )}

      {overlays}

    </div>
  );
};


