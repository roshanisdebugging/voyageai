import React, { useMemo } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import { useApp } from '../../context/AppContext';
import { useTrip } from '../../features/trip/TripContext';
import type { NavTab } from '../../types';
import { Home, Calendar, CalendarDays, Compass, MapPin, Sparkles, Menu, UtensilsCrossed, Car, Wallet, MessageCircle } from 'lucide-react';

type RailItem = { label: string; path: string; icon: React.ElementType; active: boolean; tab?: NavTab };

/** Desktop navigation: a narrow rail with the same places as the phone's bottom bar, plus the open trip's tools. */
export const DesktopSidebar: React.FC = () => {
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
    ...(currentTrip
      ? [{ label: 'Itinerary', path: '/trip', icon: CalendarDays, tab: 'trips' as NavTab, active: /^\/(?:trip(?:\/(?:itinerary|details|booking))?|itinerary)\/?$/i.test(pathname) }]
      : []),
    { label: 'Explore', path: '/explore', icon: Compass, tab: 'explore', active: pathname.startsWith('/explore') },
    { label: 'Map', path: '/map', icon: MapPin, active: isMap },
    { label: 'AI Guide', path: '/guide', icon: Sparkles, active: /^\/(?:guide|tour-guide)/i.test(pathname) },
    { label: 'More', path: '/more', icon: Menu, active: pathname.startsWith('/more') },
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
    `flex min-h-14 w-full shrink-0 flex-col items-center justify-center gap-1 rounded-xl text-[10px] leading-tight transition-colors ${
      active
        ? 'bg-[#E8F0EE] dark:bg-emerald-950/60 text-[#355F58] dark:text-emerald-400 font-extrabold'
        : 'text-[#5F6863] dark:text-zinc-400 font-semibold hover:bg-[#F0F2EF] dark:hover:bg-zinc-800 hover:text-[#1F2522] dark:hover:text-zinc-100'
    }`;
  const render = (item: RailItem) => (
    <button key={item.label} type="button" onClick={() => open(item)} aria-current={item.active ? 'page' : undefined} className={railButton(item.active)}>
      <item.icon className="size-5" aria-hidden="true" />
      <span>{item.label}</span>
    </button>
  );

  return (
    <aside className="hidden lg:flex w-[72px] shrink-0 min-h-0 flex-col justify-between gap-2 overflow-y-auto border-r border-[#D9DEDA] dark:border-zinc-800 bg-white dark:bg-zinc-900 p-1.5">
      <nav aria-label="Main" className="flex flex-col gap-1">
        {places.map(render)}
        {showTripTools && (
          <div className="mt-1 flex flex-col gap-1 border-t border-[#D9DEDA] dark:border-zinc-800 pt-2">{tools.map(render)}</div>
        )}
      </nav>
      <button type="button" onClick={() => openAiAssistant()} title="AI Concierge" aria-label="AI Concierge" className={railButton(false)}>
        <MessageCircle className="size-5" aria-hidden="true" />
        <span>Concierge</span>
      </button>
    </aside>
  );
};
