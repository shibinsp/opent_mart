import { useState, useEffect, useCallback } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  MapPin, 
  Search, 
  X, 
  Navigation, 
  Home, 
  Briefcase, 
  MapPinned,
  ChevronRight,
  LocateFixed,
  AlertCircle,
  Check
} from 'lucide-react';
import { Button } from '@components/common/Button';
import { cn } from '@utils/cn';
import type { UserAddress } from '@types';

// Dynamic import for Leaflet to avoid SSR issues
let L: typeof import('leaflet') | null = null;

interface LocationPickerProps {
  isOpen: boolean;
  onClose: () => void;
  onSelectLocation: (address: Partial<UserAddress>) => void;
  savedAddresses?: UserAddress[];
  initialLocation?: { lat: number; lng: number };
}

interface SearchResult {
  id: string;
  name: string;
  address: string;
  lat: number;
  lng: number;
}

// Mock search results
const mockSearchResults: SearchResult[] = [
  { id: '1', name: 'MG Road', address: 'MG Road, Bangalore, Karnataka', lat: 12.9716, lng: 77.5946 },
  { id: '2', name: 'Koramangala', address: 'Koramangala, Bangalore, Karnataka', lat: 12.9352, lng: 77.6245 },
  { id: '3', name: 'Indiranagar', address: 'Indiranagar, Bangalore, Karnataka', lat: 12.9784, lng: 77.6408 },
  { id: '4', name: 'Whitefield', address: 'Whitefield, Bangalore, Karnataka', lat: 12.9698, lng: 77.7500 },
];

export function LocationPicker({
  isOpen,
  onClose,
  onSelectLocation,
  savedAddresses = [],
  initialLocation,
}: LocationPickerProps) {
  const [searchQuery, setSearchQuery] = useState('');
  const [searchResults, setSearchResults] = useState<SearchResult[]>([]);
  const [selectedLocation, setSelectedLocation] = useState<{ lat: number; lng: number } | null>(null);
  const [isLocating, setIsLocating] = useState(false);
  const [locationError, setLocationError] = useState<string | null>(null);
  const [mapLoaded, setMapLoaded] = useState(false);
  const [addressDetails, setAddressDetails] = useState({
    houseNumber: '',
    landmark: '',
    label: 'home' as 'home' | 'work' | 'other',
  });
  const [showAddressForm, setShowAddressForm] = useState(false);

  // Load Leaflet dynamically
  useEffect(() => {
    if (isOpen && !L) {
      import('leaflet').then((leaflet) => {
        L = leaflet;
        setMapLoaded(true);
      });
    }
  }, [isOpen]);

  // Initialize map when loaded
  useEffect(() => {
    if (!mapLoaded || !isOpen || !L) return;

    const container = document.getElementById('location-map');
    if (!container) return;

    // Default to Bangalore
    const defaultLocation = initialLocation || { lat: 12.9716, lng: 77.5946 };
    
    const map = L.map('location-map').setView([defaultLocation.lat, defaultLocation.lng], 13);
    
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
      attribution: '© OpenStreetMap contributors',
    }).addTo(map);

    // Add marker
    const marker = L.marker([defaultLocation.lat, defaultLocation.lng], {
      draggable: true,
    }).addTo(map);

    marker.on('dragend', () => {
      const position = marker.getLatLng();
      setSelectedLocation({ lat: position.lat, lng: position.lng });
    });

    // Handle map click
    map.on('click', (e: import('leaflet').LeafletMouseEvent) => {
      marker.setLatLng(e.latlng);
      setSelectedLocation({ lat: e.latlng.lat, lng: e.latlng.lng });
    });

    return () => {
      map.remove();
    };
  }, [mapLoaded, isOpen, initialLocation]);

  // Search for locations
  useEffect(() => {
    if (searchQuery.length > 2) {
      // Mock search - would call geocoding API in real app
      const filtered = mockSearchResults.filter(r => 
        r.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
        r.address.toLowerCase().includes(searchQuery.toLowerCase())
      );
      setSearchResults(filtered);
    } else {
      setSearchResults([]);
    }
  }, [searchQuery]);

  const handleGetCurrentLocation = useCallback(() => {
    setIsLocating(true);
    setLocationError(null);

    if (!navigator.geolocation) {
      setLocationError('Geolocation is not supported by your browser');
      setIsLocating(false);
      return;
    }

    navigator.geolocation.getCurrentPosition(
      (position) => {
        const { latitude, longitude } = position.coords;
        setSelectedLocation({ lat: latitude, lng: longitude });
        setIsLocating(false);
        
        // Update map if loaded
        if (L) {
          const container = document.getElementById('location-map');
          if (container) {
            const map = (L as any).map && (L as any).map._leaflet_id ? null : null;
            // Map would be updated here in real implementation
          }
        }
      },
      (error) => {
        setLocationError('Unable to retrieve your location. Please enable location permissions.');
        setIsLocating(false);
      },
      { enableHighAccuracy: true, timeout: 10000, maximumAge: 0 }
    );
  }, []);

  const handleSelectSearchResult = (result: SearchResult) => {
    setSelectedLocation({ lat: result.lat, lng: result.lng });
    setSearchQuery(result.name);
    setSearchResults([]);
    setShowAddressForm(true);
  };

  const handleSaveAddress = () => {
    if (!selectedLocation) return;

    onSelectLocation({
      street_address: searchQuery,
      city: 'Bangalore', // Would be determined from geocoding
      state: 'Karnataka',
      postal_code: '',
      country: 'India',
      latitude: selectedLocation.lat,
      longitude: selectedLocation.lng,
      type: addressDetails.label,
      label: addressDetails.label === 'other' ? 'Address' : undefined,
    });

    onClose();
  };

  const getAddressIcon = (type: string) => {
    switch (type) {
      case 'home':
        return <Home className="w-5 h-5" />;
      case 'work':
        return <Briefcase className="w-5 h-5" />;
      default:
        return <MapPinned className="w-5 h-5" />;
    }
  };

  if (!isOpen) return null;

  return (
    <AnimatePresence>
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        exit={{ opacity: 0 }}
        className="fixed inset-0 bg-black/50 backdrop-blur-sm z-50 flex items-center justify-center p-4"
        onClick={onClose}
      >
        <motion.div
          initial={{ opacity: 0, scale: 0.95, y: 20 }}
          animate={{ opacity: 1, scale: 1, y: 0 }}
          exit={{ opacity: 0, scale: 0.95, y: 20 }}
          onClick={(e) => e.stopPropagation()}
          className="bg-white rounded-3xl shadow-2xl w-full max-w-4xl max-h-[90vh] overflow-hidden flex flex-col"
        >
          {/* Header */}
          <div className="flex items-center justify-between p-4 border-b border-gray-100">
            <div className="flex items-center gap-3">
              <div className="p-2 bg-primary-100 rounded-xl">
                <MapPin className="w-6 h-6 text-primary-600" />
              </div>
              <div>
                <h2 className="text-xl font-bold text-gray-900">Select Location</h2>
                <p className="text-sm text-gray-500">Choose your delivery address</p>
              </div>
            </div>
            <button
              onClick={onClose}
              className="p-2 rounded-full hover:bg-gray-100 transition-colors"
            >
              <X className="w-5 h-5 text-gray-600" />
            </button>
          </div>

          {/* Content */}
          <div className="flex-1 overflow-hidden flex flex-col lg:flex-row">
            {/* Left Panel - Search & Saved Addresses */}
            <div className="w-full lg:w-96 border-r border-gray-100 flex flex-col">
              {/* Search */}
              <div className="p-4 border-b border-gray-100">
                <div className="relative">
                  <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
                  <input
                    type="text"
                    value={searchQuery}
                    onChange={(e) => setSearchQuery(e.target.value)}
                    placeholder="Search for area, street, or landmark..."
                    className="w-full pl-10 pr-4 py-3 bg-gray-50 rounded-xl focus:outline-none focus:ring-2 focus:ring-primary-500"
                  />
                </div>

                {/* Current Location Button */}
                <button
                  onClick={handleGetCurrentLocation}
                  disabled={isLocating}
                  className="w-full mt-3 flex items-center gap-3 p-3 bg-primary-50 hover:bg-primary-100 rounded-xl transition-colors text-left"
                >
                  <div className="p-2 bg-primary-500 rounded-lg">
                    <LocateFixed className="w-4 h-4 text-white" />
                  </div>
                  <div className="flex-1">
                    <p className="font-medium text-primary-900">
                      {isLocating ? 'Getting location...' : 'Use current location'}
                    </p>
                    <p className="text-sm text-primary-600">Using GPS</p>
                  </div>
                </button>

                {/* Error Message */}
                {locationError && (
                  <div className="mt-3 p-3 bg-danger-50 rounded-xl flex items-start gap-2">
                    <AlertCircle className="w-4 h-4 text-danger-500 flex-shrink-0 mt-0.5" />
                    <p className="text-sm text-danger-700">{locationError}</p>
                  </div>
                )}

                {/* Search Results */}
                <AnimatePresence>
                  {searchResults.length > 0 && (
                    <motion.div
                      initial={{ opacity: 0, height: 0 }}
                      animate={{ opacity: 1, height: 'auto' }}
                      exit={{ opacity: 0, height: 0 }}
                      className="mt-3 bg-white rounded-xl border border-gray-100 shadow-lg overflow-hidden"
                    >
                      {searchResults.map((result) => (
                        <button
                          key={result.id}
                          onClick={() => handleSelectSearchResult(result)}
                          className="w-full flex items-start gap-3 p-3 hover:bg-gray-50 transition-colors text-left border-b border-gray-100 last:border-b-0"
                        >
                          <MapPin className="w-5 h-5 text-gray-400 flex-shrink-0 mt-0.5" />
                          <div>
                            <p className="font-medium text-gray-900">{result.name}</p>
                            <p className="text-sm text-gray-500">{result.address}</p>
                          </div>
                        </button>
                      ))}
                    </motion.div>
                  )}
                </AnimatePresence>
              </div>

              {/* Saved Addresses */}
              <div className="flex-1 overflow-y-auto p-4">
                <h3 className="text-sm font-medium text-gray-500 uppercase tracking-wider mb-3">
                  Saved Addresses
                </h3>
                
                {savedAddresses.length === 0 ? (
                  <div className="text-center py-8">
                    <MapPinned className="w-12 h-12 text-gray-300 mx-auto mb-3" />
                    <p className="text-gray-500">No saved addresses</p>
                    <p className="text-sm text-gray-400">Add an address for quick checkout</p>
                  </div>
                ) : (
                  <div className="space-y-3">
                    {savedAddresses.map((address) => (
                      <button
                        key={address.id}
                        onClick={() => {
                          onSelectLocation(address);
                          onClose();
                        }}
                        className="w-full flex items-start gap-3 p-3 rounded-xl border border-gray-200 hover:border-primary-500 hover:bg-primary-50 transition-all text-left"
                      >
                        <div className="p-2 bg-gray-100 rounded-lg text-gray-600">
                          {getAddressIcon(address.type)}
                        </div>
                        <div className="flex-1 min-w-0">
                          <div className="flex items-center gap-2">
                            <span className="font-medium text-gray-900 capitalize">
                              {address.label || address.type}
                            </span>
                            {address.is_default && (
                              <span className="px-2 py-0.5 bg-primary-100 text-primary-700 text-xs rounded-full">
                                Default
                              </span>
                            )}
                          </div>
                          <p className="text-sm text-gray-500 mt-1 line-clamp-2">
                            {address.street_address}, {address.city}
                          </p>
                        </div>
                        <ChevronRight className="w-5 h-5 text-gray-400 flex-shrink-0" />
                      </button>
                    ))}
                  </div>
                )}
              </div>
            </div>

            {/* Right Panel - Map */}
            <div className="flex-1 flex flex-col min-h-[300px] lg:min-h-0">
              {/* Map Container */}
              <div className="flex-1 relative bg-gray-100">
                <div id="location-map" className="absolute inset-0" />
                
                {!mapLoaded && (
                  <div className="absolute inset-0 flex items-center justify-center">
                    <div className="text-center">
                      <div className="w-12 h-12 border-4 border-primary-200 border-t-primary-600 rounded-full animate-spin mx-auto mb-3" />
                      <p className="text-gray-600">Loading map...</p>
                    </div>
                  </div>
                )}

                {/* Map Overlay Instructions */}
                <div className="absolute top-4 left-4 right-4 pointer-events-none">
                  <div className="bg-white/90 backdrop-blur-sm rounded-xl p-3 shadow-lg">
                    <p className="text-sm text-gray-600 flex items-center gap-2">
                      <Navigation className="w-4 h-4 text-primary-600" />
                      Drag the pin or click on the map to set your location
                    </p>
                  </div>
                </div>
              </div>

              {/* Address Form */}
              <AnimatePresence>
                {(showAddressForm || selectedLocation) && (
                  <motion.div
                    initial={{ opacity: 0, height: 0 }}
                    animate={{ opacity: 1, height: 'auto' }}
                    exit={{ opacity: 0, height: 0 }}
                    className="border-t border-gray-100 p-4 bg-gray-50"
                  >
                    <div className="space-y-4">
                      {/* House/Flat Number */}
                      <div>
                        <label className="block text-sm font-medium text-gray-700 mb-1">
                          House / Flat / Block No.
                        </label>
                        <input
                          type="text"
                          value={addressDetails.houseNumber}
                          onChange={(e) => setAddressDetails({ ...addressDetails, houseNumber: e.target.value })}
                          placeholder="e.g., 123, 4th Floor, Block A"
                          className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                        />
                      </div>

                      {/* Landmark */}
                      <div>
                        <label className="block text-sm font-medium text-gray-700 mb-1">
                          Landmark (Optional)
                        </label>
                        <input
                          type="text"
                          value={addressDetails.landmark}
                          onChange={(e) => setAddressDetails({ ...addressDetails, landmark: e.target.value })}
                          placeholder="e.g., Near City Mall"
                          className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                        />
                      </div>

                      {/* Label */}
                      <div>
                        <label className="block text-sm font-medium text-gray-700 mb-2">
                          Save as
                        </label>
                        <div className="flex gap-3">
                          {(['home', 'work', 'other'] as const).map((label) => (
                            <button
                              key={label}
                              onClick={() => setAddressDetails({ ...addressDetails, label })}
                              className={cn(
                                'flex items-center gap-2 px-4 py-2 rounded-lg border transition-all',
                                addressDetails.label === label
                                  ? 'border-primary-500 bg-primary-50 text-primary-700'
                                  : 'border-gray-300 hover:border-gray-400'
                              )}
                            >
                              {addressDetails.label === label && (
                                <Check className="w-4 h-4" />
                              )}
                              <span className="capitalize">{label}</span>
                            </button>
                          ))}
                        </div>
                      </div>

                      {/* Save Button */}
                      <Button
                        onClick={handleSaveAddress}
                        disabled={!searchQuery || !addressDetails.houseNumber}
                        fullWidth
                        size="lg"
                      >
                        Save Address
                      </Button>
                    </div>
                  </motion.div>
                )}
              </AnimatePresence>
            </div>
          </div>
        </motion.div>
      </motion.div>
    </AnimatePresence>
  );
}
