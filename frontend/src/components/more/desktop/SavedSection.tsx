import React, { useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { Bookmark, Compass, RefreshCw } from 'lucide-react';
import { useAppDispatch, useAppSelector } from '../../../store/hooks';
import { fetchSavedPlaces } from '../../../store/reducers/savedPlacesSlice';
import type { SavedPlace } from '../../../services/savedPlacesApi';
import { useSavedPlaceToggle } from '../../places/useSavedPlaceToggle';
import { useCanAddToTrip } from '../../../features/trip/useCanAddToTrip';
import { useHasActiveTrip } from '../../../features/trip/useHasActiveTrip';
import { coordsFromPair } from '../../../features/trip/tripArea';
import { usePlaceItineraryAdd } from '../../itinerary/usePlaceItineraryAdd';
import { AddToItineraryModal } from '../../itinerary/AddToItineraryModal';
import { GoogleMapsAttribution } from '../../common/GoogleMapsAttribution';
import { PlaceCard } from '../../explore/desktop/PlaceCards';
import type { ActivityItem } from '../../../types';
import { savedCoords, savedPrice } from './settingsModel';
import '../../../styles/desktop-explore.css';

const directions = (place: SavedPlace) => {
  const at = savedCoords(place.coordinates);
  const query = at ? at.join(',') : [place.title, place.location_name].filter(Boolean).join(', ');
  window.open(`https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(query)}`, '_blank', 'noopener,noreferrer');
};

/** A saved record as an Explore card shows a place. Unknown values stay empty. */
const asCard = (place: SavedPlace): ActivityItem => ({
  id: place.place_id, title: place.title, category: place.category || '', location: place.location_name || '',
  coordinates: savedCoords(place.coordinates) as [number, number], description: place.description || '',
  duration: place.duration_text && place.duration_text !== '—' ? place.duration_text : '', time: '', cost: 0, photos: [],
});

export const SavedSection: React.FC = () => {
  const navigate = useNavigate();
  const dispatch = useAppDispatch();
  const { data, isInitialized, loading, error } = useAppSelector((s) => s.savedPlaces);
  const saved = useSavedPlaceToggle(); // fetches the list, and removes with Undo
  const addToTrip = useCanAddToTrip();
  const hasTrip = useHasActiveTrip();
  const adding = usePlaceItineraryAdd();
  const empty = data.length === 0;

  useEffect(() => { dispatch(fetchSavedPlaces({})); }, [dispatch]);

  if (empty && !isInitialized && (loading || !error)) {
    return <div className="d-set-saved" role="status" aria-label="Loading your saved places">{[0, 1].map((i) => <div key={i} className="d-skeleton d-set-ghost" />)}</div>;
  }
  if (empty && !isInitialized) {
    return (
      <div className="d-set-empty" role="alert">
        <p>Couldn’t load your saved places.</p>
        <button type="button" className="d-btn d-btn-soft" onClick={() => dispatch(fetchSavedPlaces({ force: true }))}><RefreshCw className="size-4" aria-hidden="true" /> Retry</button>
      </div>
    );
  }
  if (empty) {
    return (
      <div className="d-set-empty">
        <Bookmark className="size-6" aria-hidden="true" />
        <h3>No saved places yet</h3>
        <p>Tap the bookmark on a place and it will wait for you here.</p>
        <button type="button" className="d-btn d-btn-primary" onClick={() => navigate('/explore')}><Compass className="size-4" aria-hidden="true" /> Explore places</button>
      </div>
    );
  }

  return (
    <>
      <p className="d-set-intro">
        <span>{data.length} {data.length === 1 ? 'place' : 'places'}</span>
        <GoogleMapsAttribution />
      </p>
      <div className="d-set-saved">
        {data.map((place) => {
          const at = savedCoords(place.coordinates);
          const state = addToTrip({ id: place.place_id, name: place.title, ...coordsFromPair(at) }, adding.addedPlaceDays.get(place.place_id));
          return (
            <PlaceCard
              key={place.place_id}
              place={asCard(place)}
              facts={[place.duration_text && place.duration_text !== '—' ? place.duration_text : '', savedPrice(place.cost_text)].filter(Boolean).join(' · ')}
              saved
              focused={false}
              cardRef={() => {}}
              add={state}
              hasTrip={hasTrip}
              onAdd={() => adding.open({ id: place.place_id, name: place.title, category: place.category, address: place.location_name, latitude: at?.[0], longitude: at?.[1], price_approx: place.cost_text })}
              onPlanTrip={() => navigate('/trips/new')}
              onSave={() => void saved.toggle(place)}
              onDirections={() => directions(place)}
            />
          );
        })}
      </div>
      <AddToItineraryModal {...adding.modalProps} />
    </>
  );
};
