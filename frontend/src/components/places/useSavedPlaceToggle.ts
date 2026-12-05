import { useEffect, useMemo, useRef } from 'react';
import { useToast } from '../common/UndoToast';
import { useAppDispatch, useAppSelector } from '../../store/hooks';
import { fetchSavedPlaces, savePlaceThunk, unsavePlaceThunk } from '../../store/reducers/savedPlacesSlice';
import type { SavedPlaceItem } from '../../services/savedPlacesApi';
import { savedRecord, type PlaceRef } from '../../features/trip/placeKey';

/**
 * "Save place" for cards that offer it (Home highlights, map cards). Same store and server call as Explore
 * (saved_places, optimistic with rollback), with the Undo toast. Usage:
 *   const saved = useSavedPlaceToggle(); saved.isSaved(id); saved.toggle({ place_id, title, ... })
 */
export function useSavedPlaceToggle() {
  const dispatch = useAppDispatch();
  const { showToast } = useToast();
  const savedPlaces = useAppSelector((s) => s.savedPlaces.data);

  // TTL-gated: a no-op while the cached list is fresh.
  useEffect(() => {
    dispatch(fetchSavedPlaces({}));
  }, [dispatch]);

  const toggleRef = useRef<(item: SavedPlaceItem & PlaceRef, fromUndo?: boolean) => Promise<void>>(async () => {});
  const toggle = async (item: SavedPlaceItem & PlaceRef, fromUndo = false) => {
    const record = savedRecord(savedPlaces, item);
    const wasSaved = Boolean(record);
    const { legacyId: _, ...place } = item;
    try {
      if (record) await dispatch(unsavePlaceThunk(record.place_id)).unwrap();
      else await dispatch(savePlaceThunk(place)).unwrap();
      if (!fromUndo) {
        showToast({
          message: wasSaved ? `Removed ${item.title} from saved places` : `Saved ${item.title}`,
          undo: () => toggleRef.current(item, true),
        });
      }
    } catch (err) {
      console.warn('[SAVE PLACE ERROR]', err);
      showToast({ message: "Couldn't update saved places. Please try again.", tone: 'error' });
    }
  };
  useEffect(() => {
    toggleRef.current = toggle;
  });

  const isSaved = useMemo(() => (ref: string | PlaceRef) =>
    typeof ref === 'string' ? savedPlaces.some((p) => p.place_id === ref) : Boolean(savedRecord(savedPlaces, ref)), [savedPlaces]);

  return { isSaved, toggle };
}
