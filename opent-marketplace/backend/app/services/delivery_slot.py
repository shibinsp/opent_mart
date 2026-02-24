"""
Delivery slot service for managing vendor delivery time slots.

Handles slot creation, booking, availability checks, and recurring slot generation
for the hyperlocal marketplace.
"""
from datetime import date, time, datetime, timedelta
from typing import Optional, List, Dict, Any
from uuid import UUID

from sqlalchemy import select, and_, or_, func, asc
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.delivery_slot import DeliverySlot
from app.models.vendor import Vendor


class DeliverySlotService:
    """Service class for delivery slot operations."""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def get_vendor_slots(
        self, 
        vendor_id: UUID, 
        slot_date: Optional[date] = None
    ) -> List[DeliverySlot]:
        """
        Get available delivery slots for a vendor.
        
        Args:
            vendor_id: Vendor UUID
            slot_date: Optional date filter
            
        Returns:
            List of delivery slots
        """
        query = select(DeliverySlot).where(DeliverySlot.vendor_id == vendor_id)
        
        if slot_date:
            query = query.where(DeliverySlot.slot_date == slot_date)
        else:
            # Default to today and future dates
            query = query.where(DeliverySlot.slot_date >= date.today())
        
        # Order by date and start time
        query = query.order_by(asc(DeliverySlot.slot_date), asc(DeliverySlot.start_time))
        
        result = await self.db.execute(query)
        return list(result.scalars().all())
    
    async def create_slot(
        self, 
        vendor_id: UUID, 
        slot_data: Dict[str, Any]
    ) -> DeliverySlot:
        """
        Create a new delivery slot for a vendor.
        
        Args:
            vendor_id: Vendor UUID
            slot_data: Slot data including slot_date, start_time, end_time, max_orders
            
        Returns:
            Newly created delivery slot
            
        Raises:
            ValueError: If slot data is invalid or overlapping slot exists
        """
        # Validate slot data
        slot_date = slot_data.get("slot_date")
        start_time = slot_data.get("start_time")
        end_time = slot_data.get("end_time")
        max_orders = slot_data.get("max_orders")
        
        if not all([slot_date, start_time, end_time, max_orders]):
            raise ValueError("Missing required slot data")
        
        # Validate time range
        if end_time <= start_time:
            raise ValueError("End time must be after start time")
        
        # Check minimum duration (30 minutes)
        start_datetime = datetime.combine(date.today(), start_time)
        end_datetime = datetime.combine(date.today(), end_time)
        duration = (end_datetime - start_datetime).total_seconds() / 60
        
        if duration < 30:
            raise ValueError("Slot duration must be at least 30 minutes")
        
        # Check for overlapping slots
        overlapping = await self._check_overlapping_slots(
            vendor_id, slot_date, start_time, end_time
        )
        if overlapping:
            raise ValueError("Overlapping slot already exists")
        
        # Create slot
        slot = DeliverySlot(
            vendor_id=vendor_id,
            slot_date=slot_date,
            start_time=start_time,
            end_time=end_time,
            max_orders=max_orders,
            current_orders=0,
            is_available=True
        )
        
        self.db.add(slot)
        await self.db.flush()
        await self.db.refresh(slot)
        
        return slot
    
    async def create_recurring_slots(
        self, 
        vendor_id: UUID, 
        config: Dict[str, Any]
    ) -> List[DeliverySlot]:
        """
        Bulk create recurring delivery slots.
        
        Args:
            vendor_id: Vendor UUID
            config: Configuration including:
                - start_date: Start date
                - end_date: End date
                - days_of_week: List of days (0=Monday, 6=Sunday)
                - start_time: Start time
                - end_time: End time
                - max_orders: Max orders per slot
                - slot_duration_minutes: Duration of each slot (default: 60)
                
        Returns:
            List of created delivery slots
            
        Raises:
            ValueError: If configuration is invalid
        """
        start_date = config.get("start_date")
        end_date = config.get("end_date")
        days_of_week = config.get("days_of_week", [0, 1, 2, 3, 4, 5, 6])  # All days by default
        start_time = config.get("start_time")
        end_time = config.get("end_time")
        max_orders = config.get("max_orders", 10)
        slot_duration = config.get("slot_duration_minutes", 60)
        
        if not all([start_date, end_date, start_time, end_time]):
            raise ValueError("Missing required configuration")
        
        if end_date < start_date:
            raise ValueError("End date must be on or after start date")
        
        if end_time <= start_time:
            raise ValueError("End time must be after start time")
        
        # Generate slots
        created_slots = []
        current_date = start_date
        
        while current_date <= end_date:
            # Check if this day of week should have slots
            if current_date.weekday() in days_of_week:
                # Generate time slots for this day
                current_start = datetime.combine(current_date, start_time)
                day_end = datetime.combine(current_date, end_time)
                
                while current_start < day_end:
                    slot_end = min(
                        current_start + timedelta(minutes=slot_duration),
                        day_end
                    )
                    
                    # Check if slot already exists
                    existing = await self._check_overlapping_slots(
                        vendor_id,
                        current_date,
                        current_start.time(),
                        slot_end.time()
                    )
                    
                    if not existing:
                        slot = DeliverySlot(
                            vendor_id=vendor_id,
                            slot_date=current_date,
                            start_time=current_start.time(),
                            end_time=slot_end.time(),
                            max_orders=max_orders,
                            current_orders=0,
                            is_available=True
                        )
                        self.db.add(slot)
                        created_slots.append(slot)
                    
                    current_start = slot_end
            
            current_date += timedelta(days=1)
        
        await self.db.flush()
        
        # Refresh all created slots
        for slot in created_slots:
            await self.db.refresh(slot)
        
        return created_slots
    
    async def update_slot(
        self, 
        slot_id: UUID, 
        update_data: Dict[str, Any]
    ) -> DeliverySlot:
        """
        Update a delivery slot.
        
        Args:
            slot_id: Slot UUID
            update_data: Data to update (max_orders, is_available)
            
        Returns:
            Updated delivery slot
            
        Raises:
            ValueError: If slot not found or invalid update
        """
        slot = await self._get_slot_by_id(slot_id)
        if not slot:
            raise ValueError("Delivery slot not found")
        
        # Update allowed fields
        if "max_orders" in update_data:
            new_max = update_data["max_orders"]
            if new_max < slot.current_orders:
                raise ValueError("Cannot reduce max_orders below current bookings")
            slot.max_orders = new_max
            # Update availability based on new capacity
            slot.is_available = slot.current_orders < slot.max_orders
        
        if "is_available" in update_data:
            slot.is_available = update_data["is_available"]
        
        self.db.add(slot)
        await self.db.flush()
        await self.db.refresh(slot)
        
        return slot
    
    async def delete_slot(self, slot_id: UUID) -> None:
        """
        Delete a delivery slot.
        
        Args:
            slot_id: Slot UUID
            
        Raises:
            ValueError: If slot not found or has bookings
        """
        slot = await self._get_slot_by_id(slot_id)
        if not slot:
            raise ValueError("Delivery slot not found")
        
        if slot.current_orders > 0:
            raise ValueError("Cannot delete slot with existing bookings")
        
        await self.db.delete(slot)
        await self.db.flush()
    
    async def book_slot(self, slot_id: UUID) -> DeliverySlot:
        """
        Book a delivery slot (increment current_orders).
        
        Args:
            slot_id: Slot UUID
            
        Returns:
            Updated delivery slot
            
        Raises:
            ValueError: If slot not found or full
        """
        slot = await self._get_slot_by_id(slot_id)
        if not slot:
            raise ValueError("Delivery slot not found")
        
        if not slot.can_book:
            raise ValueError("Slot is full or not available")
        
        slot.increment_booking()
        
        self.db.add(slot)
        await self.db.flush()
        await self.db.refresh(slot)
        
        return slot
    
    async def release_slot(self, slot_id: UUID) -> DeliverySlot:
        """
        Release a delivery slot booking (decrement current_orders).
        
        Args:
            slot_id: Slot UUID
            
        Returns:
            Updated delivery slot
            
        Raises:
            ValueError: If slot not found
        """
        slot = await self._get_slot_by_id(slot_id)
        if not slot:
            raise ValueError("Delivery slot not found")
        
        slot.decrement_booking()
        
        self.db.add(slot)
        await self.db.flush()
        await self.db.refresh(slot)
        
        return slot
    
    async def check_slot_availability(self, slot_id: UUID) -> Dict[str, Any]:
        """
        Check if a slot has capacity available.
        
        Args:
            slot_id: Slot UUID
            
        Returns:
            Availability information
        """
        slot = await self._get_slot_by_id(slot_id)
        if not slot:
            raise ValueError("Delivery slot not found")
        
        return {
            "slot_id": str(slot_id),
            "is_available": slot.can_book,
            "max_orders": slot.max_orders,
            "current_orders": slot.current_orders,
            "remaining_capacity": slot.remaining_capacity,
            "is_full": slot.is_full
        }
    
    async def get_available_slots(
        self, 
        vendor_id: UUID, 
        days: int = 7
    ) -> Dict[date, List[DeliverySlot]]:
        """
        Get available slots for the next N days, grouped by date.
        
        Args:
            vendor_id: Vendor UUID
            days: Number of days to look ahead (default: 7)
            
        Returns:
            Dictionary mapping dates to available slots
        """
        from_date = date.today()
        to_date = from_date + timedelta(days=days - 1)
        
        query = select(DeliverySlot).where(
            and_(
                DeliverySlot.vendor_id == vendor_id,
                DeliverySlot.slot_date >= from_date,
                DeliverySlot.slot_date <= to_date,
                DeliverySlot.is_available == True,
                DeliverySlot.current_orders < DeliverySlot.max_orders
            )
        ).order_by(asc(DeliverySlot.slot_date), asc(DeliverySlot.start_time))
        
        result = await self.db.execute(query)
        slots = result.scalars().all()
        
        # Group by date
        grouped_slots: Dict[date, List[DeliverySlot]] = {}
        for slot in slots:
            if slot.slot_date not in grouped_slots:
                grouped_slots[slot.slot_date] = []
            grouped_slots[slot.slot_date].append(slot)
        
        return grouped_slots
    
    async def get_slot_by_datetime(
        self,
        vendor_id: UUID,
        slot_date: date,
        start_time: time,
        end_time: time
    ) -> Optional[DeliverySlot]:
        """
        Find a slot by date and time range.
        
        Args:
            vendor_id: Vendor UUID
            slot_date: Date
            start_time: Start time
            end_time: End time
            
        Returns:
            Delivery slot or None
        """
        result = await self.db.execute(
            select(DeliverySlot).where(
                and_(
                    DeliverySlot.vendor_id == vendor_id,
                    DeliverySlot.slot_date == slot_date,
                    DeliverySlot.start_time == start_time,
                    DeliverySlot.end_time == end_time
                )
            )
        )
        return result.scalar_one_or_none()
    
    # ==================== Helper Methods ====================
    
    async def _get_slot_by_id(self, slot_id: UUID) -> Optional[DeliverySlot]:
        """Get delivery slot by ID."""
        result = await self.db.execute(
            select(DeliverySlot).where(DeliverySlot.id == slot_id)
        )
        return result.scalar_one_or_none()
    
    async def _check_overlapping_slots(
        self,
        vendor_id: UUID,
        slot_date: date,
        start_time: time,
        end_time: time
    ) -> bool:
        """
        Check if any overlapping slots exist.
        
        Args:
            vendor_id: Vendor UUID
            slot_date: Date
            start_time: Start time
            end_time: End time
            
        Returns:
            True if overlapping slot exists
        """
        result = await self.db.execute(
            select(DeliverySlot).where(
                and_(
                    DeliverySlot.vendor_id == vendor_id,
                    DeliverySlot.slot_date == slot_date,
                    or_(
                        # New slot starts during existing slot
                        and_(
                            DeliverySlot.start_time <= start_time,
                            DeliverySlot.end_time > start_time
                        ),
                        # New slot ends during existing slot
                        and_(
                            DeliverySlot.start_time < end_time,
                            DeliverySlot.end_time >= end_time
                        ),
                        # New slot completely contains existing slot
                        and_(
                            DeliverySlot.start_time >= start_time,
                            DeliverySlot.end_time <= end_time
                        )
                    )
                )
            )
        )
        return result.scalar_one_or_none() is not None
    
    async def get_vendor_capacity_summary(
        self,
        vendor_id: UUID,
        target_date: Optional[date] = None
    ) -> Dict[str, Any]:
        """
        Get capacity summary for a vendor.
        
        Args:
            vendor_id: Vendor UUID
            target_date: Optional date to check (default: today)
            
        Returns:
            Capacity summary
        """
        target_date = target_date or date.today()
        
        # Total slots for date
        total_result = await self.db.execute(
            select(func.count(DeliverySlot.id))
            .where(
                and_(
                    DeliverySlot.vendor_id == vendor_id,
                    DeliverySlot.slot_date == target_date
                )
            )
        )
        total_slots = total_result.scalar() or 0
        
        # Available slots
        available_result = await self.db.execute(
            select(func.count(DeliverySlot.id))
            .where(
                and_(
                    DeliverySlot.vendor_id == vendor_id,
                    DeliverySlot.slot_date == target_date,
                    DeliverySlot.is_available == True,
                    DeliverySlot.current_orders < DeliverySlot.max_orders
                )
            )
        )
        available_slots = available_result.scalar() or 0
        
        # Total capacity
        capacity_result = await self.db.execute(
            select(func.sum(DeliverySlot.max_orders))
            .where(
                and_(
                    DeliverySlot.vendor_id == vendor_id,
                    DeliverySlot.slot_date == target_date
                )
            )
        )
        total_capacity = capacity_result.scalar() or 0
        
        # Current bookings
        bookings_result = await self.db.execute(
            select(func.sum(DeliverySlot.current_orders))
            .where(
                and_(
                    DeliverySlot.vendor_id == vendor_id,
                    DeliverySlot.slot_date == target_date
                )
            )
        )
        current_bookings = bookings_result.scalar() or 0
        
        return {
            "vendor_id": str(vendor_id),
            "date": target_date.isoformat(),
            "total_slots": total_slots,
            "available_slots": available_slots,
            "fully_booked_slots": total_slots - available_slots,
            "total_capacity": int(total_capacity),
            "current_bookings": int(current_bookings),
            "remaining_capacity": int(total_capacity - current_bookings),
            "utilization_percentage": round(
                (current_bookings / total_capacity * 100), 2
            ) if total_capacity > 0 else 0
        }
