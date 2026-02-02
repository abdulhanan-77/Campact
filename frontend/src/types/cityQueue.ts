/** City queue item from API (Geo-Queue dashboard). */
export type CityQueueItem = {
  id: string;
  city_name: string;
  state: string;
  status: string;
  last_searched_at: string | null;
  search_count: number;
  organizations_found: number;
  created_at: string;
};

export type CityQueueList = {
  items: CityQueueItem[];
  total: number;
};
