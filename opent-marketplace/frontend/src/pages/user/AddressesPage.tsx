import { useState } from 'react';
import { Plus, MapPin, Home, Briefcase, MoreVertical, Edit2, Trash2, Check } from 'lucide-react';
import { Button } from '@components/common/Button';
import { cn } from '@utils/cn';

// Mock data - in real app, fetch from API
const mockAddresses = [
  {
    id: '1',
    type: 'home',
    label: 'Home',
    street_address: '123 Main Street, Apt 4B',
    city: 'San Francisco',
    state: 'CA',
    postal_code: '94102',
    is_default: true,
  },
  {
    id: '2',
    type: 'work',
    label: 'Office',
    street_address: '456 Market Street, Floor 12',
    city: 'San Francisco',
    state: 'CA',
    postal_code: '94103',
    is_default: false,
  },
];

const typeIcons = {
  home: Home,
  work: Briefcase,
  other: MapPin,
};

export default function AddressesPage() {
  const [addresses, setAddresses] = useState(mockAddresses);
  const [showAddForm, setShowAddForm] = useState(false);

  const handleSetDefault = (id: string) => {
    setAddresses(
      addresses.map((addr) => ({
        ...addr,
        is_default: addr.id === id,
      }))
    );
  };

  const handleDelete = (id: string) => {
    if (confirm('Are you sure you want to delete this address?')) {
      setAddresses(addresses.filter((addr) => addr.id !== id));
    }
  };

  return (
    <div className="mx-auto max-w-3xl px-4 py-8 sm:px-6 lg:px-8">
      <div className="flex items-center justify-between">
        <h1 className="text-3xl font-bold text-gray-900">My Addresses</h1>
        <Button
          leftIcon={<Plus className="h-4 w-4" />}
          onClick={() => setShowAddForm(true)}
        >
          Add Address
        </Button>
      </div>

      {/* Add Address Form */}
      {showAddForm && (
        <div className="mt-6 rounded-xl bg-white p-6 shadow-sm ring-1 ring-gray-100">
          <h2 className="font-semibold text-gray-900">Add New Address</h2>
          <AddressForm onCancel={() => setShowAddForm(false)} />
        </div>
      )}

      {/* Addresses List */}
      <div className="mt-6 space-y-4">
        {addresses.map((address) => {
          const Icon = typeIcons[address.type as keyof typeof typeIcons];
          return (
            <div
              key={address.id}
              className={cn(
                'relative rounded-xl bg-white p-6 shadow-sm ring-1',
                address.is_default ? 'ring-primary-600' : 'ring-gray-100'
              )}
            >
              {address.is_default && (
                <span className="absolute right-4 top-4 flex items-center gap-1 text-xs font-medium text-primary-600">
                  <Check className="h-3 w-3" />
                  Default
                </span>
              )}

              <div className="flex items-start gap-4">
                <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-primary-100 text-primary-600">
                  <Icon className="h-5 w-5" />
                </div>
                <div className="flex-1">
                  <div className="flex items-center gap-2">
                    <h3 className="font-semibold text-gray-900">
                      {address.label}
                    </h3>
                    <span className="rounded-full bg-gray-100 px-2 py-0.5 text-xs capitalize text-gray-600">
                      {address.type}
                    </span>
                  </div>
                  <p className="mt-1 text-gray-600">{address.street_address}</p>
                  <p className="text-gray-600">
                    {address.city}, {address.state} {address.postal_code}
                  </p>
                </div>
              </div>

              <div className="mt-4 flex gap-2">
                {!address.is_default && (
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => handleSetDefault(address.id)}
                  >
                    Set as Default
                  </Button>
                )}
                <Button variant="ghost" size="sm" leftIcon={<Edit2 className="h-4 w-4" />}>
                  Edit
                </Button>
                <Button
                  variant="ghost"
                  size="sm"
                  leftIcon={<Trash2 className="h-4 w-4" />}
                  onClick={() => handleDelete(address.id)}
                >
                  Delete
                </Button>
              </div>
            </div>
          );
        })}
      </div>

      {addresses.length === 0 && (
        <div className="mt-8 text-center">
          <div className="mx-auto flex h-16 w-16 items-center justify-center rounded-full bg-gray-100">
            <MapPin className="h-8 w-8 text-gray-400" />
          </div>
          <h3 className="mt-4 text-lg font-medium text-gray-900">
            No addresses yet
          </h3>
          <p className="mt-2 text-gray-600">
            Add an address to make checkout faster
          </p>
        </div>
      )}
    </div>
  );
}

function AddressForm({ onCancel }: { onCancel: () => void }) {
  return (
    <form className="mt-4 space-y-4">
      <div className="grid gap-4 sm:grid-cols-2">
        <div>
          <label className="block text-sm font-medium text-gray-700">
            Address Type
          </label>
          <select className="mt-1 block w-full rounded-lg border border-gray-300 px-3 py-2 text-sm focus:border-primary-500 focus:outline-none focus:ring-2 focus:ring-primary-500/20">
            <option value="home">Home</option>
            <option value="work">Work</option>
            <option value="other">Other</option>
          </select>
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700">
            Label (Optional)
          </label>
          <input
            type="text"
            placeholder="e.g., My Apartment"
            className="mt-1 block w-full rounded-lg border border-gray-300 px-3 py-2 text-sm focus:border-primary-500 focus:outline-none focus:ring-2 focus:ring-primary-500/20"
          />
        </div>
      </div>

      <div>
        <label className="block text-sm font-medium text-gray-700">
          Street Address
        </label>
        <input
          type="text"
          className="mt-1 block w-full rounded-lg border border-gray-300 px-3 py-2 text-sm focus:border-primary-500 focus:outline-none focus:ring-2 focus:ring-primary-500/20"
        />
      </div>

      <div className="grid gap-4 sm:grid-cols-3">
        <div>
          <label className="block text-sm font-medium text-gray-700">City</label>
          <input
            type="text"
            className="mt-1 block w-full rounded-lg border border-gray-300 px-3 py-2 text-sm focus:border-primary-500 focus:outline-none focus:ring-2 focus:ring-primary-500/20"
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700">State</label>
          <input
            type="text"
            className="mt-1 block w-full rounded-lg border border-gray-300 px-3 py-2 text-sm focus:border-primary-500 focus:outline-none focus:ring-2 focus:ring-primary-500/20"
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700">
            Postal Code
          </label>
          <input
            type="text"
            className="mt-1 block w-full rounded-lg border border-gray-300 px-3 py-2 text-sm focus:border-primary-500 focus:outline-none focus:ring-2 focus:ring-primary-500/20"
          />
        </div>
      </div>

      <div className="flex gap-4 pt-4">
        <Button type="button" variant="outline" onClick={onCancel}>
          Cancel
        </Button>
        <Button type="submit">Save Address</Button>
      </div>
    </form>
  );
}
