"""
General helper utilities.
"""
import random
import string
from datetime import datetime, timezone
from typing import Optional
from uuid import UUID


def generate_otp(length: int = 6) -> str:
    """
    Generate a random numeric OTP.
    
    Args:
        length: Length of the OTP
        
    Returns:
        Random numeric OTP string
    """
    return "".join(random.choices(string.digits, k=length))


def generate_random_string(length: int = 32) -> str:
    """
    Generate a random alphanumeric string.
    
    Args:
        length: Length of the string
        
    Returns:
        Random alphanumeric string
    """
    return "".join(random.choices(string.ascii_letters + string.digits, k=length))


def utc_now() -> datetime:
    """
    Get current UTC datetime.
    
    Returns:
        Current UTC datetime
    """
    return datetime.now(timezone.utc)


def format_datetime(dt: Optional[datetime]) -> Optional[str]:
    """
    Format datetime to ISO format string.
    
    Args:
        dt: Datetime object
        
    Returns:
        ISO format string or None
    """
    if dt is None:
        return None
    return dt.isoformat()


def uuid_to_str(uuid: Optional[UUID]) -> Optional[str]:
    """
    Convert UUID to string.
    
    Args:
        uuid: UUID object
        
    Returns:
        String representation or None
    """
    if uuid is None:
        return None
    return str(uuid)
