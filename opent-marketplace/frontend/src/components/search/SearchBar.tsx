import { useState, useRef, useEffect, useCallback } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  Search, 
  X, 
  MapPin, 
  Mic,
  Clock,
  TrendingUp,
  ArrowRight,
  ShoppingBag,
  Store,
  Sparkles
} from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import { cn } from '@utils/cn';
import { Button } from '@components/common/Button';

interface SearchSuggestion {
  id: string;
  type: 'product' | 'vendor' | 'category' | 'recent' | 'trending';
  title: string;
  subtitle?: string;
  image?: string;
  url: string;
}

interface SearchBarProps {
  location?: string;
  onLocationClick?: () => void;
  placeholder?: string;
  size?: 'sm' | 'md' | 'lg';
  variant?: 'default' | 'pill' | 'minimal';
  className?: string;
  onSearch?: (query: string) => void;
  showVoiceSearch?: boolean;
}

// Mock suggestions - would come from API in real app
const mockSuggestions: SearchSuggestion[] = [
  { id: '1', type: 'trending', title: 'Organic Vegetables', subtitle: 'Popular search', url: '/products?q=organic+vegetables' },
  { id: '2', type: 'trending', title: 'Fresh Milk', subtitle: 'Popular search', url: '/products?q=fresh+milk' },
  { id: '3', type: 'category', title: 'Groceries', subtitle: 'Category', url: '/products?category=groceries' },
  { id: '4', type: 'vendor', title: 'Fresh Mart', subtitle: 'Vendor', image: '/placeholder-logo.jpg', url: '/vendors/fresh-mart' },
];

const recentSearches: string[] = [
  'Bread and butter',
  'Fresh fruits',
  'Green vegetables',
  'Milk products',
];

export function SearchBar({
  location = 'Detecting location...',
  onLocationClick,
  placeholder = 'Search for products, vendors, or categories...',
  size = 'md',
  variant = 'default',
  className,
  onSearch,
  showVoiceSearch = true,
}: SearchBarProps) {
  const [query, setQuery] = useState('');
  const [isFocused, setIsFocused] = useState(false);
  const [suggestions, setSuggestions] = useState<SearchSuggestion[]>([]);
  const [isListening, setIsListening] = useState(false);
  const [selectedIndex, setSelectedIndex] = useState(-1);
  const inputRef = useRef<HTMLInputElement>(null);
  const containerRef = useRef<HTMLDivElement>(null);
  const navigate = useNavigate();

  // Handle click outside to close dropdown
  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (containerRef.current && !containerRef.current.contains(event.target as Node)) {
        setIsFocused(false);
      }
    };

    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  // Update suggestions based on query
  useEffect(() => {
    if (query.length > 0) {
      // Filter mock suggestions based on query
      const filtered = mockSuggestions.filter(s => 
        s.title.toLowerCase().includes(query.toLowerCase())
      );
      setSuggestions(filtered);
      setSelectedIndex(-1);
    } else {
      setSuggestions([]);
    }
  }, [query]);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (query.trim()) {
      onSearch?.(query);
      navigate(`/products?q=${encodeURIComponent(query)}`);
      setIsFocused(false);
      // Save to recent searches (would be persisted in real app)
      if (!recentSearches.includes(query)) {
        recentSearches.unshift(query);
        if (recentSearches.length > 5) recentSearches.pop();
      }
    }
  };

  const handleSuggestionClick = (suggestion: SearchSuggestion) => {
    navigate(suggestion.url);
    setIsFocused(false);
    setQuery('');
  };

  const handleRecentSearchClick = (search: string) => {
    setQuery(search);
    navigate(`/products?q=${encodeURIComponent(search)}`);
    setIsFocused(false);
  };

  const clearSearch = () => {
    setQuery('');
    inputRef.current?.focus();
  };

  const handleVoiceSearch = () => {
    if (!('webkitSpeechRecognition' in window)) {
      alert('Voice search is not supported in your browser');
      return;
    }

    setIsListening(true);
    
    // Mock voice search - in real app would use Web Speech API
    setTimeout(() => {
      setIsListening(false);
      setQuery('Fresh vegetables');
      inputRef.current?.focus();
    }, 2000);
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    const allSuggestions = query.length > 0 ? suggestions : [];
    
    switch (e.key) {
      case 'ArrowDown':
        e.preventDefault();
        setSelectedIndex(prev => 
          prev < allSuggestions.length - 1 ? prev + 1 : prev
        );
        break;
      case 'ArrowUp':
        e.preventDefault();
        setSelectedIndex(prev => (prev > 0 ? prev - 1 : -1));
        break;
      case 'Enter':
        if (selectedIndex >= 0 && allSuggestions[selectedIndex]) {
          handleSuggestionClick(allSuggestions[selectedIndex]);
        } else {
          handleSubmit(e);
        }
        break;
      case 'Escape':
        setIsFocused(false);
        inputRef.current?.blur();
        break;
    }
  };

  const sizeClasses = {
    sm: 'h-10 text-sm',
    md: 'h-12 text-base',
    lg: 'h-14 text-lg',
  };

  const iconSizes = {
    sm: 'w-4 h-4',
    md: 'w-5 h-5',
    lg: 'w-6 h-6',
  };

  if (variant === 'pill') {
    return (
      <div ref={containerRef} className={cn('relative', className)}>
        <form onSubmit={handleSubmit}>
          <div
            className={cn(
              'flex items-center bg-white rounded-full shadow-lg transition-all duration-200',
              isFocused && 'ring-2 ring-primary-500 ring-offset-2',
              sizeClasses[size]
            )}
          >
            {/* Location Button */}
            <button
              type="button"
              onClick={onLocationClick}
              className="flex items-center gap-2 px-4 py-2 text-gray-600 hover:text-gray-900 border-r border-gray-200"
            >
              <MapPin className={iconSizes[size]} />
              <span className="hidden sm:block max-w-[120px] truncate text-sm">
                {location}
              </span>
            </button>

            {/* Search Input */}
            <div className="flex-1 relative">
              <input
                ref={inputRef}
                type="text"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                onFocus={() => setIsFocused(true)}
                onKeyDown={handleKeyDown}
                placeholder={placeholder}
                className="w-full px-4 bg-transparent focus:outline-none text-gray-900 placeholder-gray-400"
              />
            </div>

            {/* Voice Search */}
            {showVoiceSearch && (
              <button
                type="button"
                onClick={handleVoiceSearch}
                className={cn(
                  'p-2 mr-1 rounded-full transition-colors',
                  isListening ? 'bg-danger-100 text-danger-600 animate-pulse' : 'text-gray-400 hover:text-gray-600'
                )}
                aria-label="Voice search"
              >
                <Mic className={iconSizes[size]} />
              </button>
            )}

            {/* Search Button */}
            <Button
              type="submit"
              size={size === 'lg' ? 'md' : 'sm'}
              className="rounded-full mr-1"
            >
              <Search className={iconSizes[size]} />
            </Button>
          </div>
        </form>

        {/* Dropdown */}
        <AnimatePresence>
          {isFocused && (
            <motion.div
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: 10 }}
              className="absolute top-full left-0 right-0 mt-2 bg-white rounded-2xl shadow-xl border border-gray-100 overflow-hidden z-50"
            >
              {query.length === 0 ? (
                <div className="p-4">
                  {/* Recent Searches */}
                  {recentSearches.length > 0 && (
                    <div className="mb-4">
                      <div className="flex items-center justify-between mb-2">
                        <h4 className="text-sm font-medium text-gray-500 flex items-center gap-2">
                          <Clock className="w-4 h-4" />
                          Recent Searches
                        </h4>
                        <button 
                          onClick={() => recentSearches.length = 0}
                          className="text-xs text-primary-600 hover:text-primary-700"
                        >
                          Clear
                        </button>
                      </div>
                      <div className="flex flex-wrap gap-2">
                        {recentSearches.map((search, index) => (
                          <button
                            key={index}
                            onClick={() => handleRecentSearchClick(search)}
                            className="px-3 py-1.5 bg-gray-100 hover:bg-gray-200 rounded-full text-sm text-gray-700 transition-colors"
                          >
                            {search}
                          </button>
                        ))}
                      </div>
                    </div>
                  )}

                  {/* Trending */}
                  <div>
                    <h4 className="text-sm font-medium text-gray-500 flex items-center gap-2 mb-2">
                      <TrendingUp className="w-4 h-4" />
                      Trending Now
                    </h4>
                    <div className="space-y-1">
                      {mockSuggestions
                        .filter(s => s.type === 'trending')
                        .map((suggestion) => (
                          <button
                            key={suggestion.id}
                            onClick={() => handleSuggestionClick(suggestion)}
                            className="w-full flex items-center gap-3 p-2 hover:bg-gray-50 rounded-lg transition-colors text-left"
                          >
                            <div className="w-8 h-8 rounded-lg bg-secondary-100 flex items-center justify-center">
                              <Sparkles className="w-4 h-4 text-secondary-600" />
                            </div>
                            <div>
                              <p className="font-medium text-gray-900">{suggestion.title}</p>
                              <p className="text-xs text-gray-500">{suggestion.subtitle}</p>
                            </div>
                          </button>
                        ))}
                    </div>
                  </div>
                </div>
              ) : (
                <div className="p-2">
                  {suggestions.length > 0 ? (
                    <div className="space-y-1">
                      {suggestions.map((suggestion, index) => (
                        <button
                          key={suggestion.id}
                          onClick={() => handleSuggestionClick(suggestion)}
                          className={cn(
                            'w-full flex items-center gap-3 p-3 rounded-xl transition-colors text-left',
                            selectedIndex === index ? 'bg-primary-50' : 'hover:bg-gray-50'
                          )}
                        >
                          {suggestion.image ? (
                            <img
                              src={suggestion.image}
                              alt=""
                              className="w-10 h-10 rounded-lg object-cover"
                            />
                          ) : (
                            <div className="w-10 h-10 rounded-lg bg-gray-100 flex items-center justify-center">
                              {suggestion.type === 'product' && <ShoppingBag className="w-5 h-5 text-gray-500" />}
                              {suggestion.type === 'vendor' && <Store className="w-5 h-5 text-gray-500" />}
                              {suggestion.type === 'category' && <Sparkles className="w-5 h-5 text-gray-500" />}
                            </div>
                          )}
                          <div className="flex-1">
                            <p className="font-medium text-gray-900">{suggestion.title}</p>
                            <p className="text-xs text-gray-500">{suggestion.subtitle}</p>
                          </div>
                          <ArrowRight className="w-4 h-4 text-gray-400" />
                        </button>
                      ))}
                    </div>
                  ) : (
                    <div className="p-8 text-center">
                      <p className="text-gray-500">No results found for "{query}"</p>
                      <p className="text-sm text-gray-400 mt-1">Try a different search term</p>
                    </div>
                  )}
                </div>
              )}
            </motion.div>
          )}
        </AnimatePresence>
      </div>
    );
  }

  // Default variant
  return (
    <div ref={containerRef} className={cn('relative', className)}>
      <form onSubmit={handleSubmit}>
        <div
          className={cn(
            'flex items-center bg-white rounded-xl border-2 transition-all duration-200',
            isFocused 
              ? 'border-primary-500 shadow-lg shadow-primary-500/10' 
              : 'border-gray-200 hover:border-gray-300',
            sizeClasses[size]
          )}
        >
          {/* Search Icon */}
          <div className="pl-4 pr-2">
            <Search className={cn('text-gray-400', iconSizes[size])} />
          </div>

          {/* Search Input */}
          <input
            ref={inputRef}
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            onFocus={() => setIsFocused(true)}
            onKeyDown={handleKeyDown}
            placeholder={placeholder}
            className="flex-1 bg-transparent focus:outline-none text-gray-900 placeholder-gray-400"
          />

          {/* Clear Button */}
          <AnimatePresence>
            {query && (
              <motion.button
                initial={{ opacity: 0, scale: 0.8 }}
                animate={{ opacity: 1, scale: 1 }}
                exit={{ opacity: 0, scale: 0.8 }}
                type="button"
                onClick={clearSearch}
                className="p-1 mr-2 rounded-full hover:bg-gray-100 text-gray-400"
              >
                <X className="w-4 h-4" />
              </motion.button>
            )}
          </AnimatePresence>

          {/* Voice Search */}
          {showVoiceSearch && (
            <button
              type="button"
              onClick={handleVoiceSearch}
              className={cn(
                'p-2 mr-2 rounded-lg transition-colors',
                isListening ? 'bg-danger-100 text-danger-600 animate-pulse' : 'text-gray-400 hover:text-gray-600 hover:bg-gray-100'
              )}
              aria-label="Voice search"
            >
              <Mic className={iconSizes[size]} />
            </button>
          )}

          {/* Search Button */}
          <Button
            type="submit"
            size={size === 'lg' ? 'md' : 'sm'}
            className="rounded-lg mr-1"
          >
            Search
          </Button>
        </div>
      </form>

      {/* Dropdown */}
      <AnimatePresence>
        {isFocused && (
          <motion.div
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: 10 }}
            className="absolute top-full left-0 right-0 mt-2 bg-white rounded-2xl shadow-xl border border-gray-100 overflow-hidden z-50"
          >
            {query.length === 0 ? (
              <div className="p-4">
                {/* Recent Searches */}
                {recentSearches.length > 0 && (
                  <div className="mb-4">
                    <div className="flex items-center justify-between mb-2">
                      <h4 className="text-sm font-medium text-gray-500 flex items-center gap-2">
                        <Clock className="w-4 h-4" />
                        Recent Searches
                      </h4>
                    </div>
                    <div className="space-y-1">
                      {recentSearches.map((search, index) => (
                        <button
                          key={index}
                          onClick={() => handleRecentSearchClick(search)}
                          className="w-full flex items-center gap-3 p-2 hover:bg-gray-50 rounded-lg transition-colors text-left"
                        >
                          <Clock className="w-4 h-4 text-gray-400" />
                          <span className="text-gray-700">{search}</span>
                        </button>
                      ))}
                    </div>
                  </div>
                )}

                {/* Trending */}
                <div>
                  <h4 className="text-sm font-medium text-gray-500 flex items-center gap-2 mb-2">
                    <TrendingUp className="w-4 h-4" />
                    Trending Now
                  </h4>
                  <div className="space-y-1">
                    {mockSuggestions
                      .filter(s => s.type === 'trending')
                      .map((suggestion) => (
                        <button
                          key={suggestion.id}
                          onClick={() => handleSuggestionClick(suggestion)}
                          className="w-full flex items-center gap-3 p-2 hover:bg-gray-50 rounded-lg transition-colors text-left"
                        >
                          <TrendingUp className="w-4 h-4 text-secondary-500" />
                          <span className="text-gray-700">{suggestion.title}</span>
                        </button>
                      ))}
                  </div>
                </div>
              </div>
            ) : (
              <div className="p-2">
                {suggestions.length > 0 ? (
                  <div className="space-y-1">
                    {suggestions.map((suggestion, index) => (
                      <button
                        key={suggestion.id}
                        onClick={() => handleSuggestionClick(suggestion)}
                        className={cn(
                          'w-full flex items-center gap-3 p-3 rounded-xl transition-colors text-left',
                          selectedIndex === index ? 'bg-primary-50' : 'hover:bg-gray-50'
                        )}
                      >
                        <Search className="w-4 h-4 text-gray-400" />
                        <span className="text-gray-700">{suggestion.title}</span>
                      </button>
                    ))}
                  </div>
                ) : (
                  <div className="p-8 text-center">
                    <p className="text-gray-500">No results found</p>
                    <p className="text-sm text-gray-400 mt-1">Press Enter to search for "{query}"</p>
                  </div>
                )}
              </div>
            )}
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}
