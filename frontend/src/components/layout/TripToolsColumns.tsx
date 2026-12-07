import React from 'react';
import { DESKTOP_QUERY, useMediaQuery } from '../../hooks/useMediaQuery';
import { useIsRoomy } from '../../hooks/useIsRoomy';
import { TripToolsRow } from './TripToolsRow';
import { useTripTools } from './tripTools';

/**
 * Food, Rides and Expenses on desktop: the page on the left, the trip tools in a right column
 * like the itinerary's (above the page when there is no room). Otherwise the page is left as it is.
 */
export const TripToolsColumns: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const isDesktop = useMediaQuery(DESKTOP_QUERY);
  const { showTripTools } = useTripTools();
  const [ref, roomy] = useIsRoomy();
  const on = isDesktop && showTripTools;

  // The same elements in every layout (`contents` = no box), so resizing never remounts the page.
  const page = <div key="page" className={on ? 'min-w-0' : 'contents'}>{children}</div>;
  const side = on && (
    <aside key="side" aria-label="Trip tools" className={roomy ? 'sticky top-0' : 'mx-auto w-full max-w-xl'}>
      <TripToolsRow />
    </aside>
  );

  return (
    <div
      ref={ref}
      className={!on ? 'contents' : roomy ? 'mx-auto grid w-full max-w-[72rem] grid-cols-[minmax(0,1fr)_20rem] items-start gap-6' : 'flex w-full flex-col gap-4'}
    >
      {roomy ? [page, side] : [side, page]}
    </div>
  );
};
