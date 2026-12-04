import React, { useState, useEffect, useRef } from 'react';
import { useToast } from './UndoToast';
import { useApp } from '../../context/AppContext';
import { MapPin, Star, Navigation, Sparkles, X, Car, Heart, Check, Loader2 } from 'lucide-react';
import { checkPlaceSaved } from '../../services/savedPlacesApi';
import { useAppDispatch, useAppSelector } from '../../store/hooks';
import { fetchSavedPlaces, savePlaceThunk, unsavePlaceThunk, selectIsPlaceSaved } from '../../store/reducers/savedPlacesSlice';
import { useDialogKeys } from '../../hooks/useDialogKeys';

export interface PlaceDetailItem {
  id: string;
  name: string;
  category?: string;
  rating?: number;
  distanceText?: string;
  durationText?: string;
  estimatedCost?: number;
  description?: string;
  address?: string;
  latitude?: number;
  longitude?: number;
  is_mock?: boolean;
  _isMock?: boolean;
}

interface PlaceDetailSheetProps {
  item: PlaceDetailItem | null;
  onClose: () => void;
}

// The hooks live in PlaceDetailSheetBody, which only mounts when there is an item,
// so they always run in the same order (no hooks after an early return).
export const PlaceDetailSheet: React.FC<PlaceDetailSheetProps> = ({ item, onClose }) => {
  if (!item) return null;
  return <PlaceDetailSheetBody item={item} onClose={onClose} />;
};

const PlaceDetailSheetBody: React.FC<{ item: PlaceDetailItem; onClose: () => void }> = ({ item, onClose }) => {
  const { openInAppNavigation, openCabModal, openAiAssistant } = useApp();

  const dispatch = useAppDispatch();
  // undefined until the saved-places slice has loaded; then checkPlaceSaved() is the fallback.
  const sliceSaved = useAppSelector((s) => selectIsPlaceSaved(s, item.id));
  const [fallbackSaved, setFallbackSaved] = useState<boolean>(false);
  const isSaved = sliceSaved ?? fallbackSaved;
  const dialogRef = useRef<HTMLDivElement>(null);
  useDialogKeys(true, onClose, dialogRef);
  const sliceLoadedRef = React.useRef(false);
  sliceLoadedRef.current = sliceSaved !== undefined;
  const { showToast } = useToast();
  const handleToggleSaveRef = React.useRef<(fromUndo?: boolean) => Promise<void>>(async () => {});
  const [isSaving, setIsSaving] = useState<boolean>(false);
  const [toastMessage, setToastMessage] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    dispatch(fetchSavedPlaces({})); // TTL-gated
    if (item.id && !sliceLoadedRef.current) {
      checkPlaceSaved(item.id).then((saved) => {
        if (active) setFallbackSaved(saved);
      });
    } else {
      setFallbackSaved(false);
    }
    return () => {
      active = false;
    };
  }, [item.id, dispatch]);

  const hasCoordinates = typeof item.latitude === 'number' && typeof item.longitude === 'number' && !isNaN(item.latitude) && !isNaN(item.longitude);

  const handleToggleSave = async (fromUndo = false) => {
    if (!item || isSaving) return;
    setIsSaving(true);
    const previous = isSaved;
    const nextState = !previous;
    setFallbackSaved(nextState);

    try {
      // The thunks update the slice optimistically and restore it if the request fails.
      if (nextState) {
        await dispatch(savePlaceThunk({
          place_id: item.id,
          title: item.name,
          category: item.category,
          rating: item.rating,
          location_name: item.address || item.name,
          location: item.address || item.name,
          coordinates: hasCoordinates ? [item.latitude!, item.longitude!] : undefined,
          distance_text: item.distanceText,
          duration_text: item.durationText,
          cost_text: item.estimatedCost == null ? undefined : item.estimatedCost > 0 ? `₹${item.estimatedCost}` : 'Free',
          description: item.description,
        })).unwrap();
        if (!fromUndo) showToast({ message: 'Saved to your places', undo: () => handleToggleSaveRef.current(true) });
      } else {
        await dispatch(unsavePlaceThunk(item.id)).unwrap();
        if (!fromUndo) showToast({ message: 'Removed from saved places', undo: () => handleToggleSaveRef.current(true) });
      }
    } catch (err: any) {
      setFallbackSaved(previous);
      setToastMessage(typeof err === 'string' ? err : err?.message || 'Action failed. Please try again.');
    } finally {
      setIsSaving(false);
      setTimeout(() => setToastMessage(null), 3000);
    }
  };

  useEffect(() => {
    handleToggleSaveRef.current = handleToggleSave;
  });

  const handleNavigate = () => {
    if (!hasCoordinates || item.latitude === undefined || item.longitude === undefined) return;
    openInAppNavigation({
      title: item.name,
      locationName: item.address || item.name,
      coordinates: [item.latitude, item.longitude],
    });
    onClose();
  };

  const handleBookCab = () => {
    openCabModal(item.name);
    onClose();
  };

  const handleAskAI = () => {
    openAiAssistant(`Tell me more about ${item.name}, including timings, best entry spots, and history.`);
    onClose();
  };

  return (
    <div ref={dialogRef} className="fixed inset-0 z-[99999] flex items-end sm:items-center justify-center p-0 sm:p-4 bg-[#1F2522]/40 backdrop-blur-xs animate-fadeIn">
      <div className="w-full max-w-lg max-h-[85vh] sm:max-h-[90vh] overflow-y-auto bg-[var(--color-surface)] border border-[var(--color-border)] rounded-t-3xl sm:rounded-3xl p-6 pb-20 sm:pb-6 mb-16 sm:mb-0 space-y-5 shadow-2xl animate-slideUp text-[var(--color-text-primary)] relative">
        
        {/* Floating Toast Notification */}
        {toastMessage && (
          <div className="absolute top-3 left-1/2 -translate-x-1/2 z-50 px-4 py-2 rounded-xl bg-[#1F2522] text-white text-xs font-bold shadow-lg animate-fadeIn flex items-center gap-2">
            <Check className="w-4 h-4 text-teal-400" />
            <span>{toastMessage}</span>
          </div>
        )}

        {/* Header */}
        <div className="flex items-start justify-between gap-4 border-b border-[var(--color-border)] pb-4">
          <div className="space-y-1 min-w-0">
            <div className="flex items-center gap-2">
              <span className="px-2.5 py-0.5 rounded-md bg-[var(--color-surface-elevated)] text-[var(--color-primary)] font-bold text-[11px] uppercase tracking-wider border border-[var(--color-border)]">
                {item.category || 'Attraction'}
              </span>
              {item.rating && (
                <div className="flex items-center gap-1 text-xs font-bold text-amber-700 dark:text-amber-300">
                  <Star className="w-3.5 h-3.5 fill-amber-500 text-amber-500" />
                  <span>{item.rating}</span>
                </div>
              )}
            </div>
            <h2 className="text-xl sm:text-2xl font-extrabold text-[var(--color-text-primary)] truncate leading-tight">{item.name}</h2>
            {item.address && (
              <p className="text-xs text-[var(--color-text-secondary)] flex items-center gap-1 font-medium">
                <MapPin className="w-3.5 h-3.5 text-[var(--color-primary)] shrink-0" />
                <span className="truncate">{item.address}</span>
              </p>
            )}
          </div>

          <div className="flex items-center gap-2 shrink-0">
            <button
              type="button"
              onClick={() => handleToggleSave()}
              disabled={isSaving}
              className={`w-10 h-10 rounded-full flex items-center justify-center transition-all press-scale border ${
                isSaved
                  ? 'bg-rose-50 border-rose-200 text-rose-600 dark:bg-rose-950 dark:border-rose-800 dark:text-rose-300'
                  : 'bg-[var(--color-surface-elevated)] border-[var(--color-border)] text-[var(--color-text-secondary)] hover:text-rose-600'
              }`}
              aria-label={isSaved ? 'Remove from saved places' : 'Save this spot'}
              title={isSaved ? 'Saved to Favorites' : 'Save Spot'}
            >
              {isSaving ? (
                <Loader2 className="w-4 h-4 animate-spin" />
              ) : (
                <Heart className={`w-5 h-5 transition-transform ${isSaved ? 'fill-rose-600 text-rose-600 scale-110' : ''}`} />
              )}
            </button>

            <button
              type="button"
              onClick={onClose}
              className="w-10 h-10 rounded-full bg-[var(--color-surface-elevated)] border border-[var(--color-border)] flex items-center justify-center text-[var(--color-text-secondary)] hover:text-[var(--color-text-primary)]"
              aria-label="Close details"
            >
              <X className="w-5 h-5" />
            </button>
          </div>
        </div>

        {/* Info Blocks */}
        <div className="grid grid-cols-3 gap-2">
          <div className="p-3 rounded-2xl bg-[var(--color-surface-elevated)] border border-[var(--color-border)] text-center">
            <span className="text-[10px] font-bold text-[var(--color-text-secondary)] uppercase block">Distance</span>
            <span className="text-sm font-extrabold text-[var(--color-text-primary)]">{item.distanceText || '—'}</span>
          </div>

          <div className="p-3 rounded-2xl bg-[var(--color-surface-elevated)] border border-[var(--color-border)] text-center">
            <span className="text-[10px] font-bold text-[var(--color-text-secondary)] uppercase block">Duration</span>
            <span className="text-sm font-extrabold text-[var(--color-text-primary)]">{item.durationText || '—'}</span>
          </div>

          <div className="p-3 rounded-2xl bg-[var(--color-surface-elevated)] border border-[var(--color-border)] text-center">
            <span className="text-[10px] font-bold text-[var(--color-text-secondary)] uppercase block">Est. Cost</span>
            <span className="text-sm font-extrabold text-[var(--color-primary)]">
              {item.estimatedCost == null ? '—' : item.estimatedCost > 0 ? `₹${item.estimatedCost}` : 'Free'}
            </span>
          </div>
        </div>

        {/* Description */}
        <div className="space-y-1">
          <h4 className="text-xs font-bold text-[var(--color-text-secondary)] uppercase tracking-wider">About This Place</h4>
          <p className="text-sm text-[var(--color-text-primary)] leading-relaxed font-medium">
            {item.description || 'No description available yet.'}
          </p>
        </div>

        {/* Action Buttons (Large, Thumb-Friendly) */}
        <div className="space-y-2.5 pt-2">
          {/* Primary Action Button */}
          <button
            type="button"
            onClick={handleNavigate}
            disabled={!hasCoordinates}
            className="w-full py-4 rounded-2xl bg-[#355F58] dark:bg-[var(--color-primary)] hover:bg-[#2C504A] dark:hover:bg-[var(--color-primary-light)] disabled:opacity-50 disabled:cursor-not-allowed text-white dark:text-zinc-950 font-extrabold text-base flex items-center justify-center gap-2 shadow-xs press-scale min-h-[54px]"
          >
            <Navigation className="w-5 h-5" />
            <span>{hasCoordinates ? 'Navigate / Get Directions' : 'Directions Unavailable'}</span>
          </button>

          <div className="grid grid-cols-2 gap-2">
            <button
              type="button"
              onClick={handleBookCab}
              className="py-3.5 rounded-2xl bg-[var(--color-surface-elevated)] border border-[var(--color-border)] text-[var(--color-text-primary)] font-bold text-xs flex items-center justify-center gap-1.5 hover:border-[var(--color-primary)] min-h-[48px]"
            >
              <Car className="w-4 h-4 text-[var(--color-primary)]" />
              <span>Book Ride</span>
            </button>

            <button
              type="button"
              onClick={handleAskAI}
              className="py-3.5 rounded-2xl bg-[var(--color-surface-elevated)] border border-[var(--color-border)] text-[var(--color-primary)] font-bold text-xs flex items-center justify-center gap-1.5 hover:border-[var(--color-primary)] min-h-[48px]"
            >
              <Sparkles className="w-4 h-4 text-[var(--color-primary)]" />
              <span>Ask AI Guide</span>
            </button>
          </div>
        </div>

      </div>
    </div>
  );
};
