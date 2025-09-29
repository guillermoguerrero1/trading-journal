"""Compatibility shim for TradingJournal.

This file keeps the old import path working by re-exporting TradingJournal
from the package under src/trading_journal.
"""

from src.trading_journal.trading_journal import TradingJournal

__all__ = ['TradingJournal']