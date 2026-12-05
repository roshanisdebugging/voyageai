import React, { useEffect, useRef, useState } from 'react';
import { ArrowLeft, Bookmark, Check, Clock, ExternalLink, Globe, Loader2, MapPin, Navigation, Phone, Plus, Star, Volume2, VolumeX } from 'lucide-react';
import { getApiBaseUrl, getDefaultFetchOptions } from '../../../config/apiConfig';
import { GoogleMapsAttribution } from '../../common/GoogleMapsAttribution';
import type { AddToTripState } from '../../../features/trip/useCanAddToTrip';
import { farKm, noLocationReason, originLabel, type travelPlan } from '../../../services/deviceLocationLogic';
import type { DeviceLocationState } from '../../../services/deviceLocationLogic';
import type { RouteResult } from '../../../services/routesApi';
import { formatRouteSummary, formatStraightLine, ROUTE_MODES, type RouteMode } from '../mapLogic';
import { getCanonicalCategory } from '../mapCategoryConfig';
import type { PlaceItem } from '../MapView';
import { CATEGORY_ICONS, typeLabel } from './categoryIcons';
import { hasGoogleDetails } from './mapPanelModel';

export interface RouteView {
  plan: ReturnType<typeof travelPlan>;
  device: DeviceLocationState;
  /** The route asked for this place, if any. */
  asked: { status: 'loading' | 'ok' | 'error' | 'needs_location'; result?: RouteResult; message?: string } | null;
  mode: RouteMode;
  onMode: (mode: RouteMode) => void;
  onOrigin: () => void;
  onRetryLocation: () => void;
}

interface Props {
  place: PlaceItem;
  onBack: () => void;
  saved: boolean;
  onSave: () => void;
  add: AddToTripState;
  onAdd: () => void;
  audio: { playing: boolean; loading: boolean; onToggle: () => void };
  onDirections: () => void;
  /** Null when this place can't be routed to (no real position in India). */
  route: RouteView | null;
  mapDown: boolean;
}

interface Details { open_now?: boolean | null; hours?: string[]; phone?: string | null; website?: string | null; summary?: string | null }

/** Google's hours and contact. Asked for with a button: each place costs one Place Details call. */
const Hours: React.FC<{ placeId: string }> = ({ placeId }) => {
  const [state, setState] = useState<{ status: 'idle' | 'loading' | 'error' } | { status: 'ok'; details: Details }>({ status: 'idle' });
  const load = async () => {
    setState({ status: 'loading' });
    try {
      const res = await fetch(`${getApiBaseUrl()}/api/places/details?place_id=${encodeURIComponent(placeId)}`, getDefaultFetchOptions());
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      setState({ status: 'ok', details: await res.json() });
    } catch {
      setState({ status: 'error' });
    }
  };
  if (state.status !== 'ok') {
    return (
      <div className="d-md-block">
        <button type="button" className="d-btn d-btn-plain !px-2" disabled={state.status === 'loading'} onClick={load}>
          {state.status === 'loading' ? <Loader2 className="size-4 animate-spin motion-reduce:animate-none" aria-hidden="true" /> : <Clock className="size-4" aria-hidden="true" />}
          {state.status === 'error' ? 'Try opening hours again' : 'Show opening hours'}
        </button>
        {state.status === 'error' && <p role="alert" className="d-md-note px-2">Couldn't load the hours.</p>}
      </div>
    );
  }
  const { open_now, hours = [], phone, website, summary } = state.details;
  return (
    <div className="d-md-block space-y-2 px-2">
      {summary && <p className="d-md-text">{summary}</p>}
      {typeof open_now === 'boolean' && <p className="d-md-open" data-open={open_now}>{open_now ? 'Open now' : 'Closed now'}</p>}
      {hours.length > 0
        ? <ul className="d-md-hours">{hours.map((line) => <li key={line}>{line}</li>)}</ul>
        : <p className="d-md-note">Opening hours aren't listed.</p>}
      {phone && <p className="d-md-contact"><Phone className="size-4" aria-hidden="true" /><a href={`tel:${phone.replace(/\s/g, '')}`}>{phone}</a></p>}
      {website && /^https?:\/\//.test(website) && <p className="d-md-contact"><Globe className="size-4" aria-hidden="true" /><a href={website} target="_blank" rel="noreferrer">Website</a></p>}
      <div className="flex justify-end"><GoogleMapsAttribution /></div>
    </div>
  );
};

const RouteInfo: React.FC<{ route: RouteView }> = ({ route }) => {
  const { plan, device, asked, mode } = route;
  const usable = plan.kind === 'route' || plan.kind === 'here' || plan.kind === 'far';
  const from = usable && device.reading ? originLabel(device.reading.accuracy_m)
    : plan.kind === 'poor' ? noLocationReason('poor')
    : plan.kind === 'no-location' ? noLocationReason(plan.reason) : '';
  return (
    <div className="d-md-route">
      <div className="flex items-center justify-between gap-2">
        <button type="button" className="d-md-from" disabled={!device.reading} onClick={route.onOrigin}>
          <Navigation className="size-3.5 shrink-0" aria-hidden="true" /><span className="truncate">{from}</span>
        </button>
        {!usable && <button type="button" className="d-btn d-btn-plain !min-h-8 !px-2" disabled={device.status === 'loading'} onClick={route.onRetryLocation}>Use my location again</button>}
      </div>
      {plan.kind === 'here' && <p className="d-md-summary" role="status">You’re here</p>}
      {plan.kind === 'far' && <p className="d-md-summary" role="status">You’re far from this place ({farKm(plan.straightM)})</p>}
      {plan.kind === 'poor' && <p className="d-md-summary" role="status">{formatStraightLine(plan.straightM)} (straight-line)</p>}
      {asked && plan.kind === 'route' && (
        <>
          <div role="radiogroup" aria-label="Travel mode" className="d-segments mt-2">
            {ROUTE_MODES.map((m) => (
              <button key={m.key} type="button" role="radio" aria-checked={mode === m.key} aria-pressed={mode === m.key} className="d-segment"
                disabled={asked.status === 'loading'} onClick={() => route.onMode(m.key)}>{m.label}</button>
            ))}
          </div>
          <div role="status" aria-live="polite">
            {asked.status === 'loading' && <p className="d-md-note flex items-center gap-2"><Loader2 className="size-4 animate-spin motion-reduce:animate-none" aria-hidden="true" /> Finding the route…</p>}
            {asked.status === 'ok' && asked.result && (
              <>
                <p className="d-md-summary">{formatRouteSummary(asked.result.distance_m, asked.result.duration_s, asked.result.mode)}</p>
                {asked.result.mode !== 'drive' && asked.result.warning && <p className="d-md-note">{asked.result.warning}</p>}
              </>
            )}
            {asked.status === 'error' && <p className="d-md-note">{formatStraightLine(plan.straightM)} (straight-line) · {asked.message}</p>}
            {asked.status === 'needs_location' && <p className="d-md-note">Turn on location to see directions.</p>}
          </div>
        </>
      )}
    </div>
  );
};

/** One place, opened in the panel. Directions is the only filled button. */
export const PlaceDetail: React.FC<Props> = ({ place, onBack, saved, onSave, add, onAdd, audio, onDirections, route, mapDown }) => {
  const back = useRef<HTMLButtonElement>(null);
  useEffect(() => { back.current?.focus({ preventScroll: true }); }, []);
  const kind = place.canonicalCategory || getCanonicalCategory(place.category, place.name);
  const Icon = CATEGORY_ICONS[place.category === 'place' ? 'place' : kind] ?? MapPin;
  const label = place.category === 'place' ? '' : typeLabel(place.category);
  const distance = place.distanceMeters === undefined ? null : formatStraightLine(place.distanceMeters);
  return (
    <div className="d-md" onKeyDown={(e) => { if (e.key === 'Escape') onBack(); }}>
      <div className="d-md-media" data-kind={kind}>
        <Icon className="d-md-watermark" aria-hidden="true" />
        <button ref={back} type="button" className="d-md-back" onClick={onBack}><ArrowLeft className="size-4" aria-hidden="true" /> All places</button>
        <h2>{place.name}</h2>
        <p className="d-md-facts">
          {label && <span>{label}</span>}
          {distance && <span>{distance}</span>}
          {place.rating !== undefined && <span className="inline-flex items-center gap-1"><Star className="size-3.5 fill-current" aria-hidden="true" />{place.rating}</span>}
        </p>
      </div>
      <div className="d-md-body d-rise">
        {place.address && <p className="d-md-address"><MapPin className="size-4 shrink-0" aria-hidden="true" /><span>{place.address}</span></p>}
        {place.description && <p className="d-md-text">{place.description}</p>}

        <button type="button" className="d-btn d-btn-primary d-md-go" onClick={onDirections}>
          {route?.plan.kind === 'route' ? <Navigation className="size-4" aria-hidden="true" /> : <ExternalLink className="size-4" aria-hidden="true" />}
          {route?.plan.kind === 'route' ? 'Directions' : 'Directions in Google Maps'}
        </button>
        {route && <RouteInfo route={route} />}

        <div className="d-md-actions">
          {add.addedDay !== undefined ? (
            <p className="d-md-added" role="status"><Check className="size-4" aria-hidden="true" /> Added to Day {add.addedDay}</p>
          ) : add.canAdd ? (
            <button type="button" className="d-btn d-btn-soft" onClick={onAdd}><Plus className="size-4" aria-hidden="true" /> Add to trip</button>
          ) : null}
          <button type="button" className="d-btn d-btn-soft" aria-pressed={saved} onClick={onSave}>
            <Bookmark className={`size-4 ${saved ? 'fill-current' : ''}`} aria-hidden="true" /> {saved ? 'Saved' : 'Save'}
          </button>
          <button type="button" className="d-btn d-btn-soft" disabled={audio.loading} aria-pressed={audio.playing} onClick={audio.onToggle}>
            {audio.loading ? <Loader2 className="size-4 animate-spin motion-reduce:animate-none" aria-hidden="true" />
              : audio.playing ? <VolumeX className="size-4" aria-hidden="true" /> : <Volume2 className="size-4" aria-hidden="true" />}
            {audio.playing ? 'Stop' : 'Listen'}
          </button>
        </div>
        {add.hint && <p className="d-md-note">{add.hint}</p>}
        {hasGoogleDetails(place.id) && !place.isMock && <Hours placeId={place.id} />}
        {mapDown && <div className="flex justify-end"><GoogleMapsAttribution /></div>}
      </div>
    </div>
  );
};
