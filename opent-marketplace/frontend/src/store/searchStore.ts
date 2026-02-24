import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import type { SearchFilters } from '@types/index';

interface SearchState {
  // Recent searches
  recentSearches: string[];
  addRecentSearch: (query: string) => void;
  removeRecentSearch: (query: string) => void;
  clearRecentSearches: () => void;

  // Active filters
  filters: SearchFilters;
  setFilters: (filters: SearchFilters) => void;
  updateFilter: <K extends keyof SearchFilters>(
    key: K,
    value: SearchFilters[K]
  ) => void;
  clearFilters: () => void;

  // Search history for suggestions
  suggestions: string[];
  setSuggestions: (suggestions: string[]) => void;
}

const MAX_RECENT_SEARCHES = 10;

const defaultFilters: SearchFilters = {
  query: '',
  sort_by: 'relevance',
};

export const useSearchStore = create<SearchState>()(
  persist(
    (set, get) => ({
      recentSearches: [],
      filters: defaultFilters,
      suggestions: [],

      addRecentSearch: (query) => {
        if (!query.trim()) return;
        
        const current = get().recentSearches;
        const filtered = current.filter((s) => s.toLowerCase() !== query.toLowerCase());
        const updated = [query, ...filtered].slice(0, MAX_RECENT_SEARCHES);
        set({ recentSearches: updated });
      },

      removeRecentSearch: (query) => {
        set((state) => ({
          recentSearches: state.recentSearches.filter((s) => s !== query),
        }));
      },

      clearRecentSearches: () => set({ recentSearches: [] }),

      setFilters: (filters) => set({ filters }),

      updateFilter: (key, value) =>
        set((state) => ({
          filters: { ...state.filters, [key]: value },
        })),

      clearFilters: () => set({ filters: defaultFilters }),

      setSuggestions: (suggestions) => set({ suggestions }),
    }),
    {
      name: 'search-storage',
      partialize: (state) => ({ recentSearches: state.recentSearches }),
    }
  )
);
