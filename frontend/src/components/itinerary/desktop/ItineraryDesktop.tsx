import React, { useCallback, useState } from 'react';
import { RefreshCw, Sparkles } from 'lucide-react';
import { todayInIndia } from '../../../features/trip/tripRepository';
import type { ItineraryDay, PlanCardMeta, Trip, TripTransport } from '../../../features/trip/types';
import { formatDateRange } from '../../home/tripDates';
import { PlanCardInfo, PlanDayLabel } from '../PlanCardInfo';
import { TravelOriginBar } from '../TravelLeg';
import { DayPicker } from './DayPicker';
import { EmptyDay, ErrorState, GeneratingState, LoadingState } from './ItineraryStates';
import { GettingThere, TripStack } from './SideColumn';
import { Timeline } from './Timeline';
import { dayLabel, nextActivity } from './itineraryModel';
import '../../../styles/desktop-itinerary.css';

/** From this content width the summary gets its own column beside the plan. */
const TWO_COLUMNS_PX = 720;

function useIsRoomy() {
  const [roomy, setRoomy] = useState(false);
  const ref = useCallback((el: HTMLDivElement | null) => {
    if (!el) return;
    const measure = () => setRoomy(el.clientWidth >= TWO_COLUMNS_PX);
    measure();
    const observer = new ResizeObserver(measure);
    observer.observe(el);
    return () => observer.disconnect();
  }, []);
  return [ref, roomy] as const;
}

interface Props {
  trip: Trip;
  days: ItineraryDay[];
  selectedDay: ItineraryDay | undefined;
  onSelectDay: (day: number) => void;
  loadFailed: boolean;
  isFetching: boolean;
  isRetrying: boolean;
  onRetry: () => void;
  planCard: PlanCardMeta | null;
  statusMessage: string | null;
  isOptimizing: boolean;
  onOptimize: () => void;
  doneBusyId: string | null;
  onToggleDone: (activityId: string, title: string, done: boolean) => void;
  transports: TripTransport[];
  travellers: number;
  booking: React.ReactNode;
  /** Export / Budget AI / Weather AI. */
  actions: React.ReactNode;
  /** Dialogs and toasts shared with the phone layout. */
  overlays: React.ReactNode;
}

/** The desktop itinerary: days and a timeline, with the trip's summary beside it. */
export const ItineraryDesktop: React.FC<Props> = (props) => {
  const { trip, days, selectedDay, planCard, loadFailed, isFetching } = props;
  const [ref, roomy] = useIsRoomy();
  const destName = trip.destination?.name || 'Trip Destination';
  const ready = !loadFailed && !isFetching && days.length > 0;
  const next = nextActivity(days, trip.startDate, todayInIndia());
  const meta = [formatDateRange(trip.startDate, trip.endDate), ready ? `${days.length} days` : null, props.travellers > 0 ? `${props.travellers} travellers` : null].filter(Boolean);

  const stack = <TripStack key="stack" trip={trip} dayCount={ready ? days.length : null} travellers={props.travellers} booking={props.booking} compact={!roomy} />;
  const transport = <GettingThere key="transport" trip={trip} transports={props.transports} />;

  const plan = (
    <div key="plan" className="min-w-0 space-y-4">
      {props.statusMessage && (
        <div role="status" className="d-card flex items-center gap-2 px-4 py-3 text-xs font-bold text-[var(--color-primary)]">
          <RefreshCw className="size-4 shrink-0 animate-spin motion-reduce:animate-none" aria-hidden="true" />
          <span>{props.statusMessage}</span>
        </div>
      )}
      {loadFailed ? <ErrorState retrying={props.isRetrying} onRetry={props.onRetry} />
        : isFetching ? <LoadingState />
        : days.length === 0 ? <GeneratingState destination={destName} />
        : (
          <>
            {/* Made from a checked plan: verification and booking notes */}
            {planCard && <div className="d-flat-card"><PlanCardInfo meta={planCard} /></div>}
            <DayPicker days={days} selected={selectedDay?.dayNumber ?? 1} onSelect={props.onSelectDay} />
            {selectedDay && (
              <div key={selectedDay.id || selectedDay.dayNumber} className="space-y-4">
                <div className="flex flex-wrap items-end justify-between gap-x-4 gap-y-1 pt-2">
                  <div className="min-w-0">
                    <h2 className="text-lg font-extrabold leading-6 text-[var(--color-text-primary)] wrap-anywhere">{selectedDay.title}</h2>
                    <p className="mt-1 text-xs font-semibold text-[var(--color-text-secondary)]">
                      {[dayLabel(selectedDay.date) ?? `Day ${selectedDay.dayNumber}`, `${selectedDay.activities.length} ${selectedDay.activities.length === 1 ? 'activity' : 'activities'}`].join(' · ')}
                    </p>
                  </div>
                  <div className="flex min-w-0 flex-wrap items-center gap-2">
                    {planCard && <PlanDayLabel meta={planCard} dayNumber={selectedDay.dayNumber} />}
                    {selectedDay.activities.length > 0 && <TravelOriginBar />}
                  </div>
                </div>
                {selectedDay.activities.length === 0 ? <EmptyDay /> : (
                  <>
                    <Timeline trip={trip} day={selectedDay} planCard={planCard} next={next} doneBusyId={props.doneBusyId} onToggleDone={props.onToggleDone} />
                    <button type="button" onClick={props.onOptimize} disabled={props.isOptimizing} className="d-btn d-btn-soft w-full !min-h-12">
                      <Sparkles className="size-4" aria-hidden="true" />
                      {props.isOptimizing ? 'Optimizing Day Route...' : `Optimize Day ${selectedDay.dayNumber} Route Flow`}
                    </button>
                  </>
                )}
              </div>
            )}
          </>
        )}
    </div>
  );

  return (
    <div ref={ref} className="d-itin mx-auto w-full max-w-[72rem] pb-12">
      <header className="flex flex-wrap items-center justify-between gap-x-6 gap-y-3">
        <div className="min-w-0">
          <h1 className="text-[30px] font-extrabold leading-9 text-[var(--color-text-primary)] wrap-anywhere">
            {destName}<span className="font-semibold text-[var(--color-text-secondary)]"> · Itinerary</span>
          </h1>
          <p className="mt-1 text-sm text-[var(--color-text-secondary)]">{meta.join(' · ')}</p>
        </div>
        <div className="d-actions">{props.actions}</div>
      </header>

      {/* Reading and Tab order follow the screen: beside the plan when there is room, above it when there isn't. */}
      {roomy ? (
        <div className="mt-8 grid grid-cols-[minmax(0,1fr)_20rem] items-start gap-6">
          {plan}
          <aside key="side" aria-label="Trip details" className="d-side">{[stack, transport]}</aside>
        </div>
      ) : (
        <div className="mt-6 flex flex-col gap-6">{[stack, plan, transport]}</div>
      )}
      {props.overlays}
    </div>
  );
};
