"""Input validation utilities for Trading Journal."""

from typing import Tuple, Optional


def validate_trade_input(
    account_name: str,
    symbol: str, 
    trade_type: str,
    quantity: float,
    price: float,
    commission: float = 0.0
) -> Tuple[bool, Optional[str]]:
    """Validate trade input parameters."""
    
    # Validate account name
    if not account_name or not account_name.strip():
        return False, "Account name cannot be empty"
    
    # Validate symbol
    if not symbol or not symbol.strip():
        return False, "Symbol cannot be empty"
    
    # Validate trade type
    if trade_type.upper() not in ['BUY', 'SELL']:
        return False, "Trade type must be 'BUY' or 'SELL'"
    
    # Validate quantity
    if quantity <= 0:
        return False, "Quantity must be positive"
    
    # Validate price
    if price <= 0:
        return False, "Price must be positive"
    
    # Validate commission
    if commission < 0:
        return False, "Commission cannot be negative"
    
    return True, None


def validate_symbol(symbol: str) -> Tuple[bool, Optional[str]]:
    """Validate trading symbol format."""
    if not symbol or not symbol.strip():
        return False, "Symbol cannot be empty"
    
    # Basic symbol validation (alphanumeric, some special chars)
    symbol = symbol.strip().upper()
    if not symbol.replace('.', '').replace('-', '').isalnum():
        return False, "Symbol contains invalid characters"
    
    if len(symbol) > 10:
        return False, "Symbol too long (max 10 characters)"
    
    return True, None


def validate_price(price: str) -> Tuple[bool, Optional[float], Optional[str]]:
    """Validate and parse price input."""
    try:
        price_float = float(price)
        if price_float <= 0:
            return False, None, "Price must be positive"
        return True, price_float, None
    except ValueError:
        return False, None, "Invalid price format"


def validate_quantity(quantity: str) -> Tuple[bool, Optional[float], Optional[str]]:
    """Validate and parse quantity input."""
    try:
        quantity_float = float(quantity)
        if quantity_float <= 0:
            return False, None, "Quantity must be positive"
        return True, quantity_float, None
    except ValueError:
        return False, None, "Invalid quantity format"


