import React, { useEffect, useState } from 'react';
import { LocateFixed } from 'lucide-react';
import type { DestinationReference } from '../types';
import { getApiBaseUrl, getDefaultFetchOptions } from '../../../config/apiConfig';
import { useDeviceLocation } from '../../../services/useDeviceLocation';
import { GoogleMapsAttribution } from '../../../components/common/GoogleMapsAttribution';
import { currentLocationChip, isFreshForOrigin } from '../currentOrigin';

/** One tap to use the device's city as the starting city. The city is kept only while this is on screen. */
export const CurrentLocationChip: React.FC<{ onPick: (place: DestinationReference) => void }> = ({ onPick }) => {
  const { reading } = useDeviceLocation();
  const [found, setFound] = useState<{ key: string; city: DestinationReference | null } | null>(null);
  // the clock for "older than 10 minutes", so a reading left on screen goes stale
  const [now, setNow] = useState(() => Date.now());
  useEffect(() => {
    const id = setInterval(() => setNow(Date.now()), 30_000);
    return () => clearInterval(id);
  }, []);
  const fresh = isFreshForOrigin(reading, now) ? reading : null;
  // about 1 km: a small move doesn't look the city up again
  const key = fresh ? `${fresh.lat.toFixed(2)},${fresh.lng.toFixed(2)}` : null;

  useEffect(() => {
    if (!key || !fresh) return;
    let alive = true;
    const options = getDefaultFetchOptions();
    fetch(`${getApiBaseUrl()}/api/location/origin-city`, {
      ...options,
      method: 'POST',
      headers: { ...(options.headers as Record<string, string>), 'Content-Type': 'application/json' },
      body: JSON.stringify({ lat: fresh.lat, lng: fresh.lng }),
    })
      .then((res) => (res.ok ? res.json() : null))
      .then((data) => { if (alive) setFound({ key, city: data?.city ?? null }); })
      .catch(() => {}); // no chip: the field works as without a location
    return () => { alive = false; };
  }, [key]); // eslint-disable-line react-hooks/exhaustive-deps

  const city = found && found.key === key ? found.city : null;
  const text = currentLocationChip(null, reading, city, now);
  if (!text || !city) return null;
  return (
    <div className="flex flex-wrap items-center gap-2">
      <button
        type="button"
        onClick={() => onPick(city)}
        className="flex min-h-11 items-center gap-1.5 rounded-[14px] border border-(--itinerary-control-border) bg-(--color-surface) px-3 text-xs font-bold hover:border-(--itinerary-accent)"
      >
        <LocateFixed className="size-4 text-(--itinerary-accent)" aria-hidden="true" /> {text}
      </button>
      <GoogleMapsAttribution className="text-(--itinerary-muted)" />
    </div>
  );
};
