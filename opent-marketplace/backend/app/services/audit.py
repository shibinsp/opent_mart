"""
Audit logging service for Opent hyperlocal marketplace.

Handles audit logging operations including:
- Action logging with before/after snapshots
- Audit log querying
- Entity change history retrieval
"""

import uuid
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any
from enum import Enum

from sqlalchemy import select, and_, desc, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.audit_log import AuditLog
from app.models.user import User


class AuditError(Exception):
    """Custom exception for audit operations."""
    
    def __init__(self, message: str, code: str = "AUDIT_ERROR"):
        self.message = message
        self.code = code
        super().__init__(self.message)


class AuditService:
    """Service for audit logging operations."""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def log_action(
        self,
        user_id: uuid.UUID,
        entity_type: str,
        entity_id: uuid.UUID,
        action: str,
        old_value: Optional[Dict[str, Any]] = None,
        new_value: Optional[Dict[str, Any]] = None,
        request: Optional[Any] = None,
    ) -> AuditLog:
        """
        Log an action to the audit trail.
        
        Args:
            user_id: User who performed the action
            entity_type: Type of entity affected (product, order, vendor, etc.)
            entity_id: ID of affected entity
            action: Action performed (create, update, delete, etc.)
            old_value: Previous state (for updates)
            new_value: New state after change
            request: HTTP request object for extracting IP and user agent
            
        Returns:
            Created AuditLog object
        """
        # Extract request info if available
        ip_address = None
        user_agent = None
        
        if request:
            # Extract from FastAPI request
            if hasattr(request, "client") and request.client:
                ip_address = request.client.host
            if hasattr(request, "headers"):
                user_agent = request.headers.get("user-agent")
        
        audit_log = AuditLog(
            user_id=user_id,
            entity_type=entity_type,
            entity_id=entity_id,
            action=action,
            old_value=old_value,
            new_value=new_value,
            ip_address=ip_address,
            user_agent=user_agent,
        )
        
        self.db.add(audit_log)
        await self.db.flush()
        
        return audit_log
    
    async def get_audit_logs(
        self,
        filters: Optional[Dict[str, Any]] = None,
        page: int = 1,
        page_size: int = 50,
    ) -> Dict[str, Any]:
        """
        Query audit logs with filters.
        
        Args:
            filters: Optional filter parameters
                - user_id: Filter by user
                - entity_type: Filter by entity type
                - entity_id: Filter by entity ID
                - action: Filter by action
                - from_date: Filter from date
                - to_date: Filter to date
            page: Page number
            page_size: Items per page
            
        Returns:
            Dictionary containing audit logs and metadata
        """
        query = select(AuditLog).options(
            selectinload(AuditLog.user)
        )
        
        # Apply filters
        if filters:
            if filters.get("user_id"):
                query = query.where(AuditLog.user_id == filters["user_id"])
            if filters.get("entity_type"):
                query = query.where(AuditLog.entity_type == filters["entity_type"])
            if filters.get("entity_id"):
                query = query.where(AuditLog.entity_id == filters["entity_id"])
            if filters.get("action"):
                query = query.where(AuditLog.action == filters["action"])
            if filters.get("from_date"):
                query = query.where(AuditLog.created_at >= filters["from_date"])
            if filters.get("to_date"):
                query = query.where(AuditLog.created_at <= filters["to_date"])
        
        # Get total count
        count_query = select(func.count()).select_from(query.subquery())
        total_result = await self.db.execute(count_query)
        total = total_result.scalar()
        
        # Apply pagination
        query = query.order_by(desc(AuditLog.created_at))
        query = query.offset((page - 1) * page_size).limit(page_size)
        
        result = await self.db.execute(query)
        logs = result.scalars().all()
        
        return {
            "items": list(logs),
            "total": total,
            "page": page,
            "page_size": page_size,
            "pages": (total + page_size - 1) // page_size,
        }
    
    async def get_entity_history(
        self,
        entity_type: str,
        entity_id: uuid.UUID,
        page: int = 1,
        page_size: int = 50,
    ) -> Dict[str, Any]:
        """
        Get change history for a specific entity.
        
        Args:
            entity_type: Type of entity
            entity_id: Entity UUID
            page: Page number
            page_size: Items per page
            
        Returns:
            Dictionary containing entity history
        """
        query = select(AuditLog).where(
            and_(
                AuditLog.entity_type == entity_type,
                AuditLog.entity_id == entity_id,
            )
        ).options(
            selectinload(AuditLog.user)
        )
        
        # Get total count
        count_query = select(func.count()).select_from(query.subquery())
        total_result = await self.db.execute(count_query)
        total = total_result.scalar()
        
        # Apply pagination
        query = query.order_by(desc(AuditLog.created_at))
        query = query.offset((page - 1) * page_size).limit(page_size)
        
        result = await self.db.execute(query)
        logs = result.scalars().all()
        
        return {
            "entity_type": entity_type,
            "entity_id": entity_id,
            "items": list(logs),
            "total": total,
            "page": page,
            "page_size": page_size,
            "pages": (total + page_size - 1) // page_size,
        }
    
    async def get_user_activity(
        self,
        user_id: uuid.UUID,
        from_date: Optional[datetime] = None,
        to_date: Optional[datetime] = None,
        page: int = 1,
        page_size: int = 50,
    ) -> Dict[str, Any]:
        """
        Get activity history for a specific user.
        
        Args:
            user_id: User UUID
            from_date: Start date filter
            to_date: End date filter
            page: Page number
            page_size: Items per page
            
        Returns:
            Dictionary containing user activity
        """
        query = select(AuditLog).where(AuditLog.user_id == user_id)
        
        if from_date:
            query = query.where(AuditLog.created_at >= from_date)
        if to_date:
            query = query.where(AuditLog.created_at <= to_date)
        
        # Get total count
        count_query = select(func.count()).select_from(query.subquery())
        total_result = await self.db.execute(count_query)
        total = total_result.scalar()
        
        # Apply pagination
        query = query.order_by(desc(AuditLog.created_at))
        query = query.offset((page - 1) * page_size).limit(page_size)
        
        result = await self.db.execute(query)
        logs = result.scalars().all()
        
        return {
            "user_id": user_id,
            "items": list(logs),
            "total": total,
            "page": page,
            "page_size": page_size,
            "pages": (total + page_size - 1) // page_size,
        }
    
    async def get_action_summary(
        self,
        from_date: Optional[datetime] = None,
        to_date: Optional[datetime] = None,
    ) -> Dict[str, Any]:
        """
        Get summary of actions in a date range.
        
        Args:
            from_date: Start date
            to_date: End date
            
        Returns:
            Dictionary containing action summary
        """
        if not to_date:
            to_date = datetime.utcnow()
        if not from_date:
            from_date = to_date - timedelta(days=30)
        
        # Total actions
        total_result = await self.db.execute(
            select(func.count()).where(
                and_(
                    AuditLog.created_at >= from_date,
                    AuditLog.created_at <= to_date,
                )
            )
        )
        total = total_result.scalar()
        
        # Actions by type
        action_query = select(
            AuditLog.action,
            func.count().label("count")
        ).where(
            and_(
                AuditLog.created_at >= from_date,
                AuditLog.created_at <= to_date,
            )
        ).group_by(AuditLog.action)
        
        action_result = await self.db.execute(action_query)
        by_action = {row.action: row.count for row in action_result.all()}
        
        # Actions by entity type
        entity_query = select(
            AuditLog.entity_type,
            func.count().label("count")
        ).where(
            and_(
                AuditLog.created_at >= from_date,
                AuditLog.created_at <= to_date,
            )
        ).group_by(AuditLog.entity_type)
        
        entity_result = await self.db.execute(entity_query)
        by_entity_type = {row.entity_type: row.count for row in entity_result.all()}
        
        # Most active users
        user_query = select(
            AuditLog.user_id,
            func.count().label("count")
        ).where(
            and_(
                AuditLog.created_at >= from_date,
                AuditLog.created_at <= to_date,
            )
        ).group_by(AuditLog.user_id).order_by(desc(func.count())).limit(10)
        
        user_result = await self.db.execute(user_query)
        top_users = [
            {"user_id": str(row.user_id), "actions": row.count}
            for row in user_result.all()
        ]
        
        return {
            "period": {
                "start": from_date,
                "end": to_date,
            },
            "total_actions": total,
            "by_action": by_action,
            "by_entity_type": by_entity_type,
            "top_users": top_users,
        }
    
    async def delete_old_logs(
        self,
        before_date: datetime,
    ) -> int:
        """
        Delete audit logs older than a specific date.
        
        Note: This should be used with caution and typically only for
        data retention compliance.
        
        Args:
            before_date: Delete logs before this date
            
        Returns:
            Number of logs deleted
        """
        result = await self.db.execute(
            select(AuditLog).where(AuditLog.created_at < before_date)
        )
        logs = result.scalars().all()
        
        count = 0
        for log in logs:
            await self.db.delete(log)
            count += 1
        
        if count > 0:
            await self.db.flush()
        
        return count
