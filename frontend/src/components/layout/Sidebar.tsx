import React, { useMemo, useState } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import { useApp } from '../../context/AppContext';
import { useTrip } from '../../features/trip/TripContext';
import type { NavTab } from '../../types';
import { useVoiceAnchor } from '../../voice/useVoiceAnchor';
import { Home, Calendar, CalendarDays, Compass, MapPin, MessagesSquare, Settings, UtensilsCrossed, Car, Wallet, MessageCircle, PanelLeftOpen, CircleArrowUp } from 'lucide-react';

type RailItem = { label: string; path: string; icon: React.ElementType; active: boolean; tab?: NavTab };

/** Desktop navigation: a narrow rail with the same places as the phone's bottom bar, plus the open trip's tools. */
export const DesktopSidebar: React.FC<{
  /** Set while the assistant panel is collapsed: the voice orb then lives here. */
  orbSlotRef: ((el: HTMLDivElement | null) => void) | null;
  onShowAssistant: () => void;
}> = ({ orbSlotRef, onShowAssistant }) => {
  const [anchor, setAnchor] = useState<HTMLDivElement | null>(null);
  // With the orb in the rail the mic's messages go to the header and the bottom corner, never over the page title.
  useVoiceAnchor(orbSlotRef ? anchor : null, 'rail');
  const { setActiveTab, setTripView, setNavigationTarget, openAiAssistant } = useApp();
  const { currentTrip } = useTrip();
  const navigate = useNavigate();
  const { pathname } = useLocation();

  // Trip tools show once the selected trip has started (today >= startDate or status ACTIVE) and a trip page is open.
  const hasTripStarted = useMemo(() => Boolean(currentTrip?.startDate)
    && (currentTrip!.status === 'ACTIVE' || new Date().toISOString().split('T')[0] >= currentTrip!.startDate), [currentTrip]);
  const showTripTools = hasTripStarted && pathname.startsWith('/trip');

  const isMap = /^\/(?:trip\/)?map\/?$/i.test(pathname);
  const places: RailItem[] = [
    { label: 'Home', path: '/', icon: Home, tab: 'home', active: pathname === '/' },
    { label: 'Trips', path: '/trips', icon: Calendar, tab: 'trips', active: pathname.startsWith('/trips') },
    { label: 'Upgrade', path: '/upgrade', icon: CircleArrowUp, active: pathname.startsWith('/upgrade') },
    ...(currentTrip
      ? [{ label: 'Itinerary', path: '/trip', icon: CalendarDays, tab: 'trips' as NavTab, active: /^\/(?:trip(?:\/(?:itinerary|details|booking))?|itinerary)\/?$/i.test(pathname) }]
      : []),
    { label: 'Explore', path: '/explore', icon: Compass, tab: 'explore', active: pathname.startsWith('/explore') },
    { label: 'Map', path: '/map', icon: MapPin, active: isMap },
    { label: 'AI Guide', path: '/guide', icon: MessagesSquare, active: /^\/(?:guide|tour-guide)/i.test(pathname) },
    { label: 'Settings', path: '/more', icon: Settings, active: pathname.startsWith('/more') },
  ];
  const tools: RailItem[] = [
    { label: 'Food', path: '/trip/food', icon: UtensilsCrossed, active: pathname.endsWith('/food') },
    { label: 'Rides', path: '/trip/rides', icon: Car, active: pathname.endsWith('/rides') },
    { label: 'Expenses', path: '/trip/expenses', icon: Wallet, active: pathname.endsWith('/expenses') },
  ];

  // The same state changes as the phone's bottom bar.
  const open = (item: RailItem) => {
    if (item.path === '/map') {
      setActiveTab('trips');
      setTripView('map');
    } else {
      setTripView('home');
      setNavigationTarget(null);
      if (item.tab) setActiveTab(item.tab);
    }
    navigate(item.path);
  };

  const railButton = (active: boolean) =>
    `flex min-h-14 w-full shrink-0 flex-col items-center justify-center gap-1 rounded-xl text-[10px] leading-tight transition-colors duration-150 ${
      active
        ? 'bg-[var(--d-soft)] text-[var(--color-primary)] font-extrabold'
        : 'text-[var(--color-text-secondary)] font-semibold hover:bg-[var(--d-soft)] hover:text-[var(--color-text-primary)]'
    }`;
  const render = (item: RailItem) => (
    <button key={item.label} type="button" onClick={() => open(item)} aria-current={item.active ? 'page' : undefined} className={railButton(item.active)}>
      <item.icon className="size-5" aria-hidden="true" />
      <span>{item.label}</span>
    </button>
  );

  return (
    <aside className="d-rail hidden lg:flex w-[76px] shrink-0 min-h-0 flex-col justify-between gap-2 overflow-y-auto overflow-x-hidden px-2 py-3">
      <div className="flex flex-col gap-1">
      {orbSlotRef && (
        <div ref={setAnchor} className="mb-2 flex flex-col items-center gap-1 border-b border-[var(--d-line)] pb-2">
          <div data-voice-orb="rail" ref={orbSlotRef} />
          <button type="button" onClick={onShowAssistant} aria-label="Show assistant" title="Show assistant" className="d-btn d-btn-plain !min-h-8">
            <PanelLeftOpen className="size-4" aria-hidden="true" />
          </button>
        </div>
      )}
      <nav aria-label="Main" className="flex flex-col gap-1">
        {places.map(render)}
        {showTripTools && (
          <div className="mt-1 flex flex-col gap-1 border-t border-[var(--d-line)] pt-2">{tools.map(render)}</div>
        )}
      </nav>
      </div>
      <button type="button" onClick={() => openAiAssistant()} title="AI Concierge" aria-label="AI Concierge" className={railButton(false)}>
        <MessageCircle className="size-5" aria-hidden="true" />
        <span>Concierge</span>
      </button>
    </aside>
  );
};
