import React, { useEffect, useRef } from 'react';
import { AlertTriangle, ArrowLeft, Bookmark, Check, Loader2, MapPin, RefreshCw, Search, SearchX, X } from 'lucide-react';
import { LocationNeeded } from '../../common/LocationNeeded';
import { GoogleMapsAttribution } from '../../common/GoogleMapsAttribution';
import type { PlaceSuggestion } from '../../../services/placesApi';
import { getCanonicalCategory } from '../mapCategoryConfig';
import type { PlaceItem } from '../MapView';
import { CATEGORY_ICONS, typeLabel } from './categoryIcons';
import { rowDistance, type MapScope } from './mapPanelModel';

export interface MapPanelProps {
  onExplore: () => void;
  search: {
    query: string;
    onQuery: (q: string) => void;
    onSubmit: () => void;
    onClear: () => void;
    searching: boolean;
    suggestions: PlaceSuggestion[];
    message: string | null;
    onPick: (s: PlaceSuggestion) => void;
  };
  scope: MapScope;
  /** The open trip's destination, when it has a point on the map; else ''. */
  destination: string;
  onScope: (scope: 'near' | 'trip') => void;
  categories: readonly { key: string; label: string }[];
  counts: Record<string, number>;
  category: string;
  onCategory: (key: string) => void;
  voiceTitle: string | null;
  onClearVoice: () => void;
  caption: string;
  places: PlaceItem[];
  total: number;
  loading: boolean;
  failed: boolean;
  onRetry: () => void;
  needsLocation: boolean;
  onLocate: () => void;
  emptyLine: string;
  banner: string | null;
  selectedId: string | null;
  onHover: (place: PlaceItem | null) => void;
  onOpen: (place: PlaceItem) => void;
  isSaved: (place: PlaceItem) => boolean;
  onSave: (place: PlaceItem) => void;
  addedDay: (place: PlaceItem) => number | undefined;
  mapDown: boolean;
  /** The opened place: it takes the list's room. */
  detail: React.ReactNode;
}

const Row: React.FC<{ place: PlaceItem; selected: boolean } & Pick<MapPanelProps, 'onHover' | 'onOpen' | 'isSaved' | 'onSave' | 'addedDay'>> = (
  { place, selected, onHover, onOpen, isSaved, onSave, addedDay },
) => {
  const ref = useRef<HTMLLIElement>(null);
  useEffect(() => { if (selected) ref.current?.scrollIntoView({ block: 'nearest' }); }, [selected]);
  const kind = place.canonicalCategory || getCanonicalCategory(place.category, place.name);
  const Icon = CATEGORY_ICONS[kind] ?? MapPin;
  const saved = isSaved(place);
  const day = addedDay(place);
  return (
    <li ref={ref} className="d-mp-row" data-selected={selected || undefined}
      onMouseEnter={() => onHover(place)} onMouseLeave={() => onHover(null)}>
      <button type="button" className="d-mp-open" onClick={() => onOpen(place)} onFocus={() => onHover(place)} onBlur={() => onHover(null)}
        aria-current={selected || undefined}>
        <span className="d-mp-tile" data-kind={kind} aria-hidden="true"><Icon className="size-5" /></span>
        <span className="min-w-0 flex-1">
          <span className="d-mp-name">{place.name}</span>
          <span className="d-mp-meta">
            <span className="truncate">{typeLabel(place.category)}</span>
            {kind === 'food' && place.rating != null && <span>★ {place.rating}</span>}
            {kind === 'food' && place.checkMenu && <span>Check menu</span>}
          </span>
          {day !== undefined && <span className="d-mp-added"><Check className="size-3 stroke-[3]" aria-hidden="true" /> Added to Day {day}</span>}
        </span>
        {rowDistance(place.distanceMeters) && <span className="d-mp-distance">{rowDistance(place.distanceMeters)}</span>}
      </button>
      <button type="button" className="d-mp-save" aria-pressed={saved} aria-label={`Save ${place.name}`} title={saved ? 'Saved' : 'Save place'} onClick={() => onSave(place)}>
        <Bookmark className={`size-4 ${saved ? 'fill-current' : ''}`} aria-hidden="true" />
      </button>
    </li>
  );
};

const Skeleton: React.FC = () => (
  <ul role="status" aria-label="Loading places" className="d-mp-list">
    {Array.from({ length: 7 }, (_, i) => (
      <li key={i} className="d-mp-row d-mp-ghost" aria-hidden="true">
        <span className="d-skeleton d-mp-tile" />
        <span className="flex-1 space-y-2"><span className="d-skeleton block h-3.5 w-3/5" /><span className="d-skeleton block h-3 w-2/5" /></span>
      </li>
    ))}
  </ul>
);

const Message: React.FC<{ icon: React.ReactNode; title: string; text?: string; danger?: boolean; children?: React.ReactNode }> = ({ icon, title, text, danger, children }) => (
  <div className="d-mp-message" role={danger ? 'alert' : 'status'}>
    <span className="d-mp-message-icon" data-danger={danger || undefined}>{icon}</span>
    <h2>{title}</h2>
    {text && <p>{text}</p>}
    {children}
  </div>
);

/** The desktop map's left column: search, filters and the ranked places; or the one place that is open. */
export const MapPanel: React.FC<MapPanelProps> = (props) => {
  const { search, places, destination, scope, banner } = props;
  const typing = !props.detail && (search.suggestions.length > 0 || Boolean(search.message));

  let body: React.ReactNode;
  if (typing) {
    body = search.suggestions.length > 0 ? (
      <>
        <ul className="d-mp-list" aria-label="Search suggestions">
          {search.suggestions.map((s) => (
            <li key={s.placeId} className="d-mp-row">
              <button type="button" className="d-mp-open" onClick={() => search.onPick(s)}>
                <span className="d-mp-tile" aria-hidden="true"><MapPin className="size-5" /></span>
                <span className="min-w-0 flex-1"><span className="d-mp-name">{s.name}</span><span className="d-mp-meta"><span className="truncate">{s.secondary}</span></span></span>
              </button>
            </li>
          ))}
        </ul>
        <div className="flex justify-end px-4 py-2"><GoogleMapsAttribution /></div>
      </>
    ) : (
      <Message icon={<SearchX className="size-6" aria-hidden="true" />} title={search.message!} text={`Nothing for “${search.query.trim()}”. Try another name.`}>
        <button type="button" className="d-btn d-btn-soft mt-3" onClick={search.onClear}>Clear search</button>
      </Message>
    );
  } else if (props.needsLocation) {
    body = (
      <div className="px-4 pb-4">
        <LocationNeeded onLocate={props.onLocate} />
        {destination && <button type="button" className="d-btn d-btn-plain mt-2 w-full justify-center" onClick={() => props.onScope('trip')}>Show places around {destination}</button>}
      </div>
    );
  } else if (props.loading) {
    body = <Skeleton />;
  } else if (props.failed) {
    body = (
      <Message danger icon={<AlertTriangle className="size-6" aria-hidden="true" />} title="Couldn't load places" text="The place search didn't answer. Try again in a moment.">
        <button type="button" className="d-btn d-btn-soft mt-3" onClick={props.onRetry}><RefreshCw className="size-4" aria-hidden="true" /> Retry</button>
      </Message>
    );
  } else if (places.length === 0) {
    body = (
      <Message icon={<SearchX className="size-6" aria-hidden="true" />} title={props.emptyLine}
        text={props.total > 0 ? 'Other categories have something to see.' : 'Move the map and search that area, or search for a place by name.'}>
        {props.total > 0
          ? <button type="button" className="d-btn d-btn-soft mt-3" onClick={() => props.onCategory('all')}>Show all {props.total}</button>
          : <button type="button" className="d-btn d-btn-soft mt-3" onClick={props.onRetry}><RefreshCw className="size-4" aria-hidden="true" /> Search again</button>}
      </Message>
    );
  } else {
    body = (
      <>
        <p className="d-mp-caption">{props.caption}</p>
        <ul className="d-mp-list d-rise" key={`${scope}-${props.category}`}>
          {places.map((place) => (
            <Row key={place.id} place={place} selected={props.selectedId === place.id} onHover={props.onHover} onOpen={props.onOpen}
              isSaved={props.isSaved} onSave={props.onSave} addedDay={props.addedDay} />
          ))}
        </ul>
        {props.mapDown && <div className="flex justify-end px-4 py-2"><GoogleMapsAttribution /></div>}
      </>
    );
  }

  return (
    <section className="d-mp" aria-label="Places">
      {props.detail ?? (
        <>
          <header className="d-mp-head">
            <div className="flex items-center justify-between gap-2">
              <h1>Map</h1>
              <button type="button" className="d-btn d-btn-plain !min-h-8 !px-2" onClick={props.onExplore}>
                <ArrowLeft className="size-4" aria-hidden="true" /> Back to Explore
              </button>
            </div>
            <div className="d-mp-search">
              {search.searching
                ? <Loader2 className="size-4 shrink-0 animate-spin motion-reduce:animate-none" aria-hidden="true" />
                : <Search className="size-4 shrink-0" aria-hidden="true" />}
              <input type="search" value={search.query} placeholder="Search a place in India" aria-label="Search a place on the map"
                onChange={(e) => search.onQuery(e.target.value)}
                onKeyDown={(e) => {
                  if (e.key === 'Enter' && search.query.trim().length >= 2) search.onSubmit();
                  if (e.key === 'Escape') search.onClear();
                }} />
              {search.query && <button type="button" onClick={search.onClear} aria-label="Clear search"><X className="size-4" aria-hidden="true" /></button>}
              <span className="sr-only" role="status">{search.searching ? 'Searching for places…' : ''}</span>
            </div>
            {!typing && (
              <>
                {destination && (
                  <div role="group" aria-label="Where to look" className="d-segments d-mp-scope">
                    <button type="button" className="d-segment" aria-pressed={scope === 'near'} onClick={() => props.onScope('near')}>Near me</button>
                    <button type="button" className="d-segment" aria-pressed={scope === 'trip'} onClick={() => props.onScope('trip')}><span className="truncate">Trip · {destination}</span></button>
                  </div>
                )}
                {!props.needsLocation && <div role="group" aria-label="Place category" className="d-mp-chips">
                  {props.voiceTitle && (
                    <button type="button" className="d-mp-chip d-mp-voice" onClick={props.onClearVoice} aria-label={`Clear: ${props.voiceTitle}`}>
                      <span className="truncate">{props.voiceTitle}</span><X className="size-3.5 shrink-0" aria-hidden="true" />
                    </button>
                  )}
                  {props.categories.map((c) => (
                    <button key={c.key} type="button" className="d-mp-chip" aria-pressed={props.category === c.key} onClick={() => props.onCategory(c.key)}>
                      {c.label}{!(props.loading || props.failed) && <span>{props.counts[c.key] ?? 0}</span>}
                    </button>
                  ))}
                </div>}
              </>
            )}
          </header>
          {!typing && banner && !props.loading && !props.needsLocation && (
            <div className="d-mp-banner" role="status">
              <p>{banner}</p>
              {destination && scope !== 'trip' && <button type="button" className="d-btn d-btn-plain !min-h-8 !px-2" onClick={() => props.onScope('trip')}>Switch to trip</button>}
            </div>
          )}
          <div className="d-mp-body">{body}</div>
        </>
      )}
    </section>
  );
};
