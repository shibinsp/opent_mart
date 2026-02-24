import { useState } from 'react';
import { cn } from '@utils/cn';
import { Badge } from '@components/common/Badge';
import { Button } from '@components/common/Button';
import {
  User,
  Phone,
  Mail,
  Plus,
  Edit2,
  Trash2,
  Search,
  Star,
  CheckCircle,
  XCircle,
  Bike,
  Car,
  AlertCircle,
} from 'lucide-react';
import { Dialog, Transition } from '@headlessui/react';
import { Fragment } from 'react';
import { Input } from '@components/common/Input';

type StaffStatus = 'active' | 'inactive' | 'on_delivery' | 'off_duty';
type VehicleType = 'bike' | 'bicycle' | 'car' | 'scooter';

interface DeliveryStaff {
  id: string;
  name: string;
  phone: string;
  email?: string;
  avatar_url?: string;
  status: StaffStatus;
  vehicle_type: VehicleType;
  vehicle_number?: string;
  rating: number;
  total_deliveries: number;
  current_location?: {
    latitude: number;
    longitude: number;
    address: string;
  };
  is_available: boolean;
  joined_at: string;
  documents_verified: boolean;
}

interface DeliveryStaffListProps {
  staff: DeliveryStaff[];
  onAdd: (staff: Omit<DeliveryStaff, 'id' | 'rating' | 'total_deliveries' | 'joined_at'>) => void;
  onEdit: (staff: DeliveryStaff) => void;
  onDelete: (staffId: string) => void;
  onToggleAvailability: (staffId: string, available: boolean) => void;
  isLoading?: boolean;
}

const statusConfig: Record<StaffStatus, { label: string; variant: 'default' | 'primary' | 'success' | 'warning' | 'danger'; icon: React.ElementType }> = {
  active: { label: 'Available', variant: 'success', icon: CheckCircle },
  inactive: { label: 'Inactive', variant: 'danger', icon: XCircle },
  on_delivery: { label: 'On Delivery', variant: 'primary', icon: Bike },
  off_duty: { label: 'Off Duty', variant: 'default', icon: AlertCircle },
};

const vehicleConfig: Record<VehicleType, { label: string; icon: React.ElementType }> = {
  bike: { label: 'Motorcycle', icon: Bike },
  bicycle: { label: 'Bicycle', icon: Bike },
  car: { label: 'Car', icon: Car },
  scooter: { label: 'Scooter', icon: Bike },
};

function StaffCard({
  staff,
  onEdit,
  onDelete,
  onToggleAvailability,
}: {
  staff: DeliveryStaff;
  onEdit: () => void;
  onDelete: () => void;
  onToggleAvailability: (available: boolean) => void;
}) {
  const status = statusConfig[staff.status];
  const StatusIcon = status.icon;
  const vehicle = vehicleConfig[staff.vehicle_type];
  const VehicleIcon = vehicle.icon;

  return (
    <div className="rounded-xl border border-gray-200 bg-white p-5 transition-shadow hover:shadow-md">
      <div className="flex items-start justify-between">
        <div className="flex items-start gap-4">
          {staff.avatar_url ? (
            <img
              src={staff.avatar_url}
              alt={staff.name}
              className="h-14 w-14 rounded-full object-cover ring-2 ring-gray-100"
            />
          ) : (
            <div className="flex h-14 w-14 items-center justify-center rounded-full bg-primary-100 ring-2 ring-gray-100">
              <User className="h-7 w-7 text-primary-600" />
            </div>
          )}

          <div>
            <div className="flex items-center gap-2">
              <h3 className="font-semibold text-gray-900">{staff.name}</h3>
              {!staff.documents_verified && (
                <Badge variant="warning" size="sm">
                  Docs Pending
                </Badge>
              )}
            </div>

            <div className="mt-1 flex items-center gap-3 text-sm text-gray-500">
              <a
                href={`tel:${staff.phone}`}
                className="flex items-center gap-1 hover:text-primary-600"
              >
                <Phone className="h-3.5 w-3.5" />
                {staff.phone}
              </a>
              {staff.email && (
                <>
                  <span>•</span>
                  <a
                    href={`mailto:${staff.email}`}
                    className="flex items-center gap-1 hover:text-primary-600"
                  >
                    <Mail className="h-3.5 w-3.5" />
                    {staff.email}
                  </a>
                </>
              )}
            </div>

            <div className="mt-2 flex flex-wrap items-center gap-2">
              <Badge variant={status.variant} size="sm">
                <StatusIcon className="mr-1 h-3 w-3" />
                {status.label}
              </Badge>

              <div className="flex items-center gap-1 rounded-full bg-gray-100 px-2 py-0.5 text-xs text-gray-600">
                <VehicleIcon className="h-3 w-3" />
                {vehicle.label}
                {staff.vehicle_number && (
                  <span className="ml-1 font-medium">({staff.vehicle_number})</span>
                )}
              </div>

              {staff.rating > 0 && (
                <div className="flex items-center gap-1 rounded-full bg-yellow-50 px-2 py-0.5 text-xs text-yellow-700">
                  <Star className="h-3 w-3 fill-yellow-400 text-yellow-400" />
                  <span className="font-medium">{staff.rating.toFixed(1)}</span>
                </div>
              )}
            </div>
          </div>
        </div>

        <div className="flex items-center gap-1">
          <button
            onClick={onEdit}
            className="rounded-lg p-2 text-gray-400 hover:bg-gray-100 hover:text-gray-600"
            title="Edit"
          >
            <Edit2 className="h-4 w-4" />
          </button>
          <button
            onClick={onDelete}
            className="rounded-lg p-2 text-gray-400 hover:bg-red-50 hover:text-red-600"
            title="Delete"
          >
            <Trash2 className="h-4 w-4" />
          </button>
        </div>
      </div>

      {/* Stats */}
      <div className="mt-4 grid grid-cols-3 gap-4 border-t border-gray-100 pt-4">
        <div>
          <p className="text-xs text-gray-500">Total Deliveries</p>
          <p className="mt-0.5 text-lg font-semibold text-gray-900">
            {staff.total_deliveries}
          </p>
        </div>
        <div>
          <p className="text-xs text-gray-500">Member Since</p>
          <p className="mt-0.5 text-sm font-medium text-gray-900">
            {new Date(staff.joined_at).toLocaleDateString('en-IN', {
              month: 'short',
              year: 'numeric',
            })}
          </p>
        </div>
        <div className="flex items-center justify-end">
          <button
            onClick={() => onToggleAvailability(!staff.is_available)}
            className={cn(
              'relative inline-flex h-6 w-11 items-center rounded-full transition-colors',
              staff.is_available ? 'bg-green-500' : 'bg-gray-300'
            )}
          >
            <span
              className={cn(
                'inline-block h-4 w-4 transform rounded-full bg-white shadow transition-transform',
                staff.is_available ? 'translate-x-6' : 'translate-x-1'
              )}
            />
          </button>
        </div>
      </div>
    </div>
  );
}

function StaffFormModal({
  isOpen,
  onClose,
  onSubmit,
  staff,
}: {
  isOpen: boolean;
  onClose: () => void;
  onSubmit: (data: Partial<DeliveryStaff>) => void;
  staff?: DeliveryStaff | null;
}) {
  const [formData, setFormData] = useState<Partial<DeliveryStaff>>({
    name: staff?.name || '',
    phone: staff?.phone || '',
    email: staff?.email || '',
    vehicle_type: staff?.vehicle_type || 'bike',
    vehicle_number: staff?.vehicle_number || '',
    is_available: staff?.is_available ?? true,
    documents_verified: staff?.documents_verified ?? false,
  });

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    onSubmit(formData);
    onClose();
  };

  return (
    <Transition appear show={isOpen} as={Fragment}>
      <Dialog as="div" className="relative z-50" onClose={onClose}>
        <Transition.Child
          as={Fragment}
          enter="ease-out duration-300"
          enterFrom="opacity-0"
          enterTo="opacity-100"
          leave="ease-in duration-200"
          leaveFrom="opacity-100"
          leaveTo="opacity-0"
        >
          <div className="fixed inset-0 bg-black/50" />
        </Transition.Child>

        <div className="fixed inset-0 overflow-y-auto">
          <div className="flex min-h-full items-center justify-center p-4">
            <Transition.Child
              as={Fragment}
              enter="ease-out duration-300"
              enterFrom="opacity-0 scale-95"
              enterTo="opacity-100 scale-100"
              leave="ease-in duration-200"
              leaveFrom="opacity-100 scale-100"
              leaveTo="opacity-0 scale-95"
            >
              <Dialog.Panel className="w-full max-w-md transform overflow-hidden rounded-2xl bg-white shadow-xl transition-all">
                <Dialog.Title className="border-b border-gray-100 px-6 py-4 text-lg font-semibold text-gray-900">
                  {staff ? 'Edit Staff Member' : 'Add New Staff Member'}
                </Dialog.Title>

                <form onSubmit={handleSubmit} className="p-6">
                  <div className="space-y-4">
                    <Input
                      label="Full Name"
                      value={formData.name}
                      onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                      required
                    />

                    <Input
                      label="Phone Number"
                      type="tel"
                      value={formData.phone}
                      onChange={(e) => setFormData({ ...formData, phone: e.target.value })}
                      required
                    />

                    <Input
                      label="Email (Optional)"
                      type="email"
                      value={formData.email}
                      onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                    />

                    <div>
                      <label className="mb-2 block text-sm font-medium text-gray-700">
                        Vehicle Type
                      </label>
                      <select
                        value={formData.vehicle_type}
                        onChange={(e) =>
                          setFormData({ ...formData, vehicle_type: e.target.value as VehicleType })
                        }
                        className="h-10 w-full rounded-lg border border-gray-300 px-3 text-sm focus:border-primary-500 focus:outline-none focus:ring-2 focus:ring-primary-500/20"
                      >
                        <option value="bike">Motorcycle</option>
                        <option value="bicycle">Bicycle</option>
                        <option value="car">Car</option>
                        <option value="scooter">Scooter</option>
                      </select>
                    </div>

                    <Input
                      label="Vehicle Number (Optional)"
                      value={formData.vehicle_number}
                      onChange={(e) =>
                        setFormData({ ...formData, vehicle_number: e.target.value })
                      }
                    />

                    <div className="flex items-center gap-4">
                      <label className="flex items-center gap-2">
                        <input
                          type="checkbox"
                          checked={formData.is_available}
                          onChange={(e) =>
                            setFormData({ ...formData, is_available: e.target.checked })
                          }
                          className="h-4 w-4 rounded border-gray-300 text-primary-600 focus:ring-primary-500"
                        />
                        <span className="text-sm text-gray-700">Available for delivery</span>
                      </label>
                    </div>
                  </div>

                  <div className="mt-6 flex items-center justify-end gap-3">
                    <Button type="button" variant="outline" onClick={onClose}>
                      Cancel
                    </Button>
                    <Button type="submit">{staff ? 'Save Changes' : 'Add Staff'}</Button>
                  </div>
                </form>
              </Dialog.Panel>
            </Transition.Child>
          </div>
        </div>
      </Dialog>
    </Transition>
  );
}

export function DeliveryStaffList({
  staff,
  onAdd,
  onEdit,
  onDelete,
  onToggleAvailability,
  isLoading,
}: DeliveryStaffListProps) {
  const [searchQuery, setSearchQuery] = useState('');
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [editingStaff, setEditingStaff] = useState<DeliveryStaff | null>(null);

  const filteredStaff = staff.filter(
    (s) =>
      s.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
      s.phone.includes(searchQuery)
  );

  const availableCount = staff.filter((s) => s.is_available).length;
  const onDeliveryCount = staff.filter((s) => s.status === 'on_delivery').length;

  const handleAdd = (data: Partial<DeliveryStaff>) => {
    onAdd(data as Omit<DeliveryStaff, 'id' | 'rating' | 'total_deliveries' | 'joined_at'>);
    setIsModalOpen(false);
  };

  const handleEdit = (data: Partial<DeliveryStaff>) => {
    if (editingStaff) {
      onEdit({ ...editingStaff, ...data } as DeliveryStaff);
    }
    setEditingStaff(null);
  };

  if (isLoading) {
    return (
      <div className="space-y-4">
        {[1, 2, 3].map((i) => (
          <div key={i} className="h-40 animate-pulse rounded-xl bg-gray-100" />
        ))}
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Stats Header */}
      <div className="grid gap-4 sm:grid-cols-3">
        <div className="rounded-xl bg-white p-5 shadow-sm ring-1 ring-gray-100">
          <p className="text-sm text-gray-500">Total Staff</p>
          <p className="mt-1 text-2xl font-bold text-gray-900">{staff.length}</p>
        </div>
        <div className="rounded-xl bg-white p-5 shadow-sm ring-1 ring-gray-100">
          <p className="text-sm text-gray-500">Available</p>
          <p className="mt-1 text-2xl font-bold text-green-600">{availableCount}</p>
        </div>
        <div className="rounded-xl bg-white p-5 shadow-sm ring-1 ring-gray-100">
          <p className="text-sm text-gray-500">On Delivery</p>
          <p className="mt-1 text-2xl font-bold text-primary-600">{onDeliveryCount}</p>
        </div>
      </div>

      {/* Toolbar */}
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div className="relative max-w-md flex-1">
          <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-gray-400" />
          <input
            type="text"
            placeholder="Search by name or phone..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="h-10 w-full rounded-lg border border-gray-300 pl-10 pr-4 text-sm focus:border-primary-500 focus:outline-none focus:ring-2 focus:ring-primary-500/20"
          />
        </div>
        <Button
          onClick={() => {
            setEditingStaff(null);
            setIsModalOpen(true);
          }}
        >
          <Plus className="mr-2 h-4 w-4" />
          Add Staff
        </Button>
      </div>

      {/* Staff Grid */}
      {filteredStaff.length > 0 ? (
        <div className="grid gap-4 lg:grid-cols-2">
          {filteredStaff.map((s) => (
            <StaffCard
              key={s.id}
              staff={s}
              onEdit={() => {
                setEditingStaff(s);
                setIsModalOpen(true);
              }}
              onDelete={() => {
                if (confirm(`Are you sure you want to remove ${s.name}?`)) {
                  onDelete(s.id);
                }
              }}
              onToggleAvailability={(available) => onToggleAvailability(s.id, available)}
            />
          ))}
        </div>
      ) : (
        <div className="flex flex-col items-center justify-center rounded-xl border border-dashed border-gray-300 bg-gray-50 py-16">
          <Bike className="h-12 w-12 text-gray-400" />
          <h3 className="mt-4 text-lg font-medium text-gray-900">No staff members found</h3>
          <p className="mt-1 text-sm text-gray-500">
            {searchQuery
              ? 'Try adjusting your search'
              : 'Add your first delivery staff member to get started'}
          </p>
          {!searchQuery && (
            <Button
              className="mt-4"
              onClick={() => {
                setEditingStaff(null);
                setIsModalOpen(true);
              }}
            >
              <Plus className="mr-2 h-4 w-4" />
              Add Staff Member
            </Button>
          )}
        </div>
      )}

      {/* Form Modal */}
      <StaffFormModal
        isOpen={isModalOpen}
        onClose={() => {
          setIsModalOpen(false);
          setEditingStaff(null);
        }}
        onSubmit={editingStaff ? handleEdit : handleAdd}
        staff={editingStaff}
      />
    </div>
  );
}

export default DeliveryStaffList;
