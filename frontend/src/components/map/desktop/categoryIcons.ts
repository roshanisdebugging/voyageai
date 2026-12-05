import { BedDouble, Landmark, MapPin, Ticket, UtensilsCrossed, type LucideIcon } from 'lucide-react';

export const CATEGORY_ICONS: Record<string, LucideIcon> = {
  sights: Landmark, food: UtensilsCrossed, hotels: BedDouble, experiences: Ticket, place: MapPin,
};

/** "tourist_attraction" -> "Tourist attraction". */
export const typeLabel = (category: string): string =>
  category ? category.charAt(0).toUpperCase() + category.slice(1).replace(/_/g, ' ').toLowerCase() : '';
