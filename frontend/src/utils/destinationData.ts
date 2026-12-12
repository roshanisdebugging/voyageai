/** A nearby restaurant. Only values the place search actually returned; unknown ones are left out. */
export interface RestaurantPlace {
  id: string;
  name: string;
  rating?: number | null;
  cuisine: string[];
  checkMenu?: boolean;
  location: string;
  coordinates: [number, number];
  distanceKm?: number | null;
  photos: string[];
}
