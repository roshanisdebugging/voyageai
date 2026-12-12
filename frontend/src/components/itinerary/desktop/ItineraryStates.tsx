import React from 'react';
import { useNavigate } from 'react-router-dom';
import { AlertTriangle, ArrowRight, CalendarOff, RefreshCw, Sparkles } from 'lucide-react';

/** Ghost stops on the timeline: the shape of a day that isn't here yet. */
const GhostStops: React.FC<{ count?: number }> = ({ count = 3 }) => (
  <div aria-hidden="true" className="d-timeline">
    {Array.from({ length: count }, (_, i) => (
      <div key={i} className="d-stop" data-state="later">
        <div className="d-skeleton mt-6 h-3 !rounded-full" />
        <div className="d-stop-rail"><span className="d-stop-dot" /></div>
        <div className="d-skeleton h-36" />
      </div>
    ))}
  </div>
);

export const LoadingState: React.FC = () => (
  <div role="status" aria-label="Loading itinerary" className="space-y-6">
    <div className="flex gap-2" aria-hidden="true">
      {[0, 1, 2, 3, 4].map((i) => <div key={i} className="d-skeleton h-10 w-20 !rounded-xl" />)}
    </div>
    <div className="d-skeleton h-6 w-48 !rounded-full" aria-hidden="true" />
    <GhostStops />
  </div>
);

export const ErrorState: React.FC<{ retrying: boolean; onRetry: () => void }> = ({ retrying, onRetry }) => (
  <div role="alert" className="d-card flex flex-col items-center gap-3 px-8 py-16 text-center">
    <span className="d-state-icon !bg-rose-500/10 !text-rose-600 dark:!text-rose-400"><AlertTriangle className="size-6" aria-hidden="true" /></span>
    <h2 className="text-lg font-extrabold text-[var(--color-text-primary)]">Couldn't load your itinerary</h2>
    <p className="text-sm text-[var(--color-text-secondary)]">Check your connection and try again.</p>
    <button type="button" onClick={onRetry} disabled={retrying} className="d-btn d-btn-primary mt-3 !min-h-12 !px-8">
      <RefreshCw className={`size-4 ${retrying ? 'animate-spin motion-reduce:animate-none' : ''}`} aria-hidden="true" /> Retry
    </button>
  </div>
);

export const GeneratingState: React.FC<{ destination: string }> = ({ destination }) => (
  <div role="status" className="space-y-6">
    <div className="d-glow">
      <div className="d-card flex items-center gap-4 p-6">
        <span className="d-state-icon d-breathe"><Sparkles className="size-6" aria-hidden="true" /></span>
        <div className="min-w-0">
          <h2 className="text-lg font-extrabold text-[var(--color-text-primary)]">Generating AI Itinerary...</h2>
          <p className="mt-1 text-sm text-[var(--color-text-secondary)]">
            Building day-by-day activities, places, and recommendations for {destination}. This usually takes a few seconds.
          </p>
        </div>
      </div>
    </div>
    <GhostStops count={2} />
  </div>
);

export const EmptyDay: React.FC = () => {
  const navigate = useNavigate();
  return (
    <div className="d-empty-day">
      <span className="d-state-icon"><CalendarOff className="size-6" aria-hidden="true" /></span>
      <h3 className="text-base font-extrabold text-[var(--color-text-primary)]">No plans this day — a free day</h3>
      <p className="text-sm text-[var(--color-text-secondary)]">Rest, wander, or add something back whenever you like.</p>
      <button type="button" onClick={() => navigate('/explore')} className="d-btn d-btn-soft mt-2">
        Find something to add <ArrowRight className="size-4" aria-hidden="true" />
      </button>
    </div>
  );
};

/** No ongoing or upcoming trip: past trips never open by themselves. */
export const NoTrip: React.FC<{ loading: boolean; pastCount: number }> = ({ loading, pastCount }) => {
  const navigate = useNavigate();
  if (loading) {
    return (
      <div role="status" aria-label="Loading your trips" className="mx-auto w-full max-w-[72rem] space-y-8">
        <div className="d-skeleton h-9 w-64 !rounded-full" />
        <div className="d-skeleton h-72 !rounded-[28px]" />
      </div>
    );
  }
  return (
    <div className="d-rise mx-auto w-full max-w-[72rem] pb-12">
      <div className="d-glow">
        <section className="rounded-[28px] bg-gradient-to-br from-[#1F2522] via-[#2C504A] to-[#487C74] p-10 text-white shadow-[var(--d-shadow)]">
          <h1 className="text-[44px] font-extrabold leading-[48px]">No current trip</h1>
          <p className="mt-3 max-w-lg text-sm text-white/80">You have no ongoing or upcoming trips. Plan your next one and we'll build the itinerary for you.</p>
          <div className="mt-8 flex flex-wrap items-center gap-2">
            <button type="button" onClick={() => navigate('/trips/new')} className="d-btn !min-h-12 bg-white !px-6 !text-sm text-[#173d34] shadow-lg hover:bg-[#E8F0EE] focus-visible:!outline-white">
              Plan a trip <ArrowRight className="size-4" aria-hidden="true" />
            </button>
            <button type="button" onClick={() => navigate('/trips', { state: { tab: 'PAST' } })} className="d-btn !min-h-12 text-white/85 hover:bg-white/10 focus-visible:!outline-white">
              Past trips{pastCount > 0 ? ` (${pastCount})` : ''}
            </button>
          </div>
        </section>
      </div>
    </div>
  );
};
