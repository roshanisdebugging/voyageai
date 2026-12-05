import React, { useState } from 'react';
import { Box, Crosshair, Layers, MapPinOff, Minus, Plus, RefreshCw, Search } from 'lucide-react';
import { MAP_TYPES, type MapTypeKey } from '../mapLogic';

interface Props {
  status: 'loading' | 'ready' | 'unavailable';
  noKey: boolean;
  onRetryMap: () => void;
  onZoom: (by: 1 | -1) => void;
  following: boolean;
  canLocate: boolean;
  onLocate: () => void;
  mapType: MapTypeKey;
  onMapType: (type: MapTypeKey) => void;
  /** Tilt works on vector maps only. */
  can3D: boolean;
  is3D: boolean;
  on3D: () => void;
  /** Shown after the user has moved the map away from what was searched. */
  onSearchArea: (() => void) | null;
}

/** Everything laid over the desktop map: the controls stack, "Search this area" and the loading and failed states. */
export const MapStage: React.FC<Props> = (props) => {
  const [types, setTypes] = useState(false);
  return (
    <div className="d-ms">
      {props.status === 'loading' && <div role="status" aria-label="Loading the map" className="d-skeleton d-ms-loading" />}
      {props.status === 'unavailable' && (
        <div className="d-ms-down" role="alert">
          <div className="d-card">
            <MapPinOff className="size-7" aria-hidden="true" />
            <h2>{props.noKey ? 'Map key not set (GOOGLE_MAPS_BROWSER_KEY on the server)' : 'Map isn’t available right now'}</h2>
            <p>Search and the places list still work.</p>
            <button type="button" className="d-btn d-btn-soft mt-2" onClick={props.onRetryMap}><RefreshCw className="size-4" aria-hidden="true" /> Retry</button>
          </div>
        </div>
      )}
      {props.status === 'ready' && (
        <>
          {props.onSearchArea && (
            <button type="button" className="d-ms-area" onClick={props.onSearchArea}><Search className="size-4" aria-hidden="true" /> Search this area</button>
          )}
          <div className="d-ms-controls" role="group" aria-label="Map controls">
            <div className="d-ms-stack">
              <button type="button" onClick={() => props.onZoom(1)} aria-label="Zoom in" title="Zoom in"><Plus className="size-5" aria-hidden="true" /></button>
              <button type="button" onClick={() => props.onZoom(-1)} aria-label="Zoom out" title="Zoom out"><Minus className="size-5" aria-hidden="true" /></button>
              <button type="button" onClick={props.onLocate} disabled={!props.canLocate} aria-pressed={props.following} aria-label="My location" title="My location">
                <Crosshair className="size-5" aria-hidden="true" />
              </button>
              <div className="relative" onKeyDown={(e) => { if (e.key === 'Escape') setTypes(false); }}>
                <button type="button" onClick={() => setTypes((v) => !v)} aria-expanded={types} aria-label="Map type" title="Map type"><Layers className="size-5" aria-hidden="true" /></button>
                {types && (
                  <div role="radiogroup" aria-label="Map type" className="d-ms-types">
                    {MAP_TYPES.map((t) => (
                      <button key={t.key} type="button" role="radio" aria-checked={props.mapType === t.key}
                        onClick={() => { props.onMapType(t.key); setTypes(false); }}>{t.label}</button>
                    ))}
                  </div>
                )}
              </div>
              {props.can3D && (
                <button type="button" onClick={props.on3D} aria-pressed={props.is3D} aria-label={props.is3D ? 'Flat map' : '3D view'} title={props.is3D ? 'Flat map' : '3D view'}>
                  <Box className="size-5" aria-hidden="true" />
                </button>
              )}
            </div>
          </div>
        </>
      )}
    </div>
  );
};
