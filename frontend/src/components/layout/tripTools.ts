import { useMemo } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import { Car, UtensilsCrossed, Wallet } from 'lucide-react';
import { useApp } from '../../context/AppContext';
import { useTrip } from '../../features/trip/TripContext';

/** The open trip's tools (Food, Rides, Expenses): what they are, when they show and what a click does. */
export function useTripTools() {
  const { setTripView, setNavigationTarget } = useApp();
  const { currentTrip } = useTrip();
  const navigate = useNavigate();
  const { pathname } = useLocation();

  // Trip tools show once the selected trip has started (today >= startDate or status ACTIVE) and a trip page is open.
  const hasTripStarted = useMemo(() => Boolean(currentTrip?.startDate)
    && (currentTrip!.status === 'ACTIVE' || new Date().toISOString().split('T')[0] >= currentTrip!.startDate), [currentTrip]);

  const tools = [
    { label: 'Food', path: '/trip/food', icon: UtensilsCrossed, active: pathname.endsWith('/food') },
    { label: 'Rides', path: '/trip/rides', icon: Car, active: pathname.endsWith('/rides') },
    { label: 'Expenses', path: '/trip/expenses', icon: Wallet, active: pathname.endsWith('/expenses') },
  ];

  const openTool = (path: string) => {
    setTripView('home');
    setNavigationTarget(null);
    navigate(path);
  };

  return { tools, openTool, showTripTools: hasTripStarted && pathname.startsWith('/trip') };
}
