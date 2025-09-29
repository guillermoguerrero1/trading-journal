"""Helper utilities for Trading Journal."""

from typing import Union
import locale


def format_currency(amount: Union[float, int], currency: str = 'USD') -> str:
    """Format amount as currency."""
    try:
        # Try to use system locale
        locale.setlocale(locale.LC_ALL, '')
        return locale.currency(amount, grouping=True)
    except (locale.Error, OSError):
        # Fallback formatting
        if currency == 'USD':
            return f"${amount:,.2f}"
        else:
            return f"{amount:,.2f} {currency}"


def format_percentage(value: float, decimals: int = 2) -> str:
    """Format value as percentage."""
    return f"{value:.{decimals}f}%"


def format_number(value: Union[float, int], decimals: int = 2) -> str:
    """Format number with specified decimal places."""
    return f"{value:,.{decimals}f}"


def truncate_string(text: str, max_length: int = 50) -> str:
    """Truncate string to maximum length with ellipsis."""
    if len(text) <= max_length:
        return text
    return text[:max_length-3] + "..."


def safe_divide(numerator: float, denominator: float, default: float = 0.0) -> float:
    """Safely divide two numbers, returning default if denominator is zero."""
    if denominator == 0:
        return default
    return numerator / denominator


