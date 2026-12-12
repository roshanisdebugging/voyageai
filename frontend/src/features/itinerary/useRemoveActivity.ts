import { useCallback, useState } from 'react';
import { useTrip } from '../trip/TripContext';
import { SwapApiError, deleteSlot, setSwapState } from './swapAlternatives';
import { changeSummary } from './swapLogic';

/** "Remove" on a slot card (phone and desktop): no confirmation, the "what changed" strip below carries Undo. */
export function useRemoveActivity(tripId: string | undefined) {
  const { refetchItinerary } = useTrip();
  const [busyId, setBusyId] = useState<string | null>(null);
  const remove = useCallback(async (slotId: string) => {
    if (!tripId || busyId) return;
    setBusyId(slotId);
    try {
      const r = await deleteSlot(tripId, slotId);
      setSwapState({ change: { tripId, text: changeSummary(r), warnings: r.warnings, canUndo: r.can_undo } });
      await refetchItinerary(tripId);
    } catch (e) {
      setSwapState({ change: { tripId, canUndo: false, warnings: [],
        text: e instanceof SwapApiError ? e.message : 'Could not remove this stop. Please try again.' } });
    } finally {
      setBusyId(null);
    }
  }, [tripId, busyId, refetchItinerary]);
  return { remove, busyId };
}
