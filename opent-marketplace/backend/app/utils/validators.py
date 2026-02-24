"""
Validation utilities.
"""
import re
from typing import Optional


def validate_phone_number(phone: str) -> tuple[bool, Optional[str]]:
    """
    Validate phone number format.
    
    Args:
        phone: Phone number string
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not phone:
        return False, "Phone number is required"
    
    # Remove all non-digit characters
    digits_only = "".join(c for c in phone if c.isdigit())
    
    if len(digits_only) < 10:
        return False, "Phone number must have at least 10 digits"
    
    if len(digits_only) > 15:
        return False, "Phone number must have at most 15 digits"
    
    return True, None


def clean_phone_number(phone: str) -> str:
    """
    Clean phone number by removing non-digit characters.
    
    Args:
        phone: Phone number string
        
    Returns:
        Cleaned phone number
    """
    return "".join(c for c in phone if c.isdigit())


def validate_password_strength(password: str) -> tuple[bool, Optional[str]]:
    """
    Validate password strength.
    
    Args:
        password: Password string
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if len(password) < 8:
        return False, "Password must be at least 8 characters long"
    
    if not re.search(r"[A-Z]", password):
        return False, "Password must contain at least one uppercase letter"
    
    if not re.search(r"[a-z]", password):
        return False, "Password must contain at least one lowercase letter"
    
    if not re.search(r"\d", password):
        return False, "Password must contain at least one digit"
    
    return True, None
