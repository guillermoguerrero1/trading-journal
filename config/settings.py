"""Configuration management for Trading Journal."""

import os
from pathlib import Path
from typing import Optional
from dataclasses import dataclass


@dataclass
class TradingJournalConfig:
    """Configuration class for Trading Journal application."""
    
    # Google Sheets Configuration
    credentials_file: str
    spreadsheet_id: str
    
    # Database Configuration
    database_path: str = "data/trading_journal.db"
    
    # Google Sheets Ranges
    trades_range: str = "Trades!A2:J1000"
    dashboard_range: str = "Dashboard!A1:B20"
    
    def __post_init__(self):
        """Validate configuration after initialization."""
        self._validate_credentials_file()
        self._ensure_database_directory()
    
    def _validate_credentials_file(self) -> None:
        """Validate that credentials file exists."""
        if not os.path.exists(self.credentials_file):
            raise FileNotFoundError(
                f"Credentials file not found: {self.credentials_file}"
            )
    
    def _ensure_database_directory(self) -> None:
        """Ensure database directory exists."""
        db_dir = Path(self.database_path).parent
        db_dir.mkdir(parents=True, exist_ok=True)
    
    @classmethod
    def from_legacy_config(cls) -> 'TradingJournalConfig':
        """Create config from legacy config.py file."""
        try:
            # Import legacy config from the root directory
            import sys
            import os
            import importlib.util
            
            # Get the path to the legacy config.py file
            root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            config_path = os.path.join(root_dir, 'config.py')
            
            if not os.path.exists(config_path):
                raise ImportError("Legacy config.py not found")
            
            # Load the legacy config module
            spec = importlib.util.spec_from_file_location("legacy_config", config_path)
            legacy_config = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(legacy_config)
            
            return cls(
                credentials_file=legacy_config.CREDENTIALS_FILE,
                spreadsheet_id=legacy_config.SPREADSHEET_ID,
                database_path=getattr(legacy_config, 'DATABASE_PATH', 'data/trading_journal.db'),
                trades_range=getattr(legacy_config, 'TRADES_RANGE', 'Trades!A2:J1000'),
                dashboard_range=getattr(legacy_config, 'DASHBOARD_RANGE', 'Dashboard!A1:B20')
            )
        except Exception as e:
            raise ImportError(
                f"Could not load legacy config.py: {e}. Please provide credentials_file and spreadsheet_id."
            )
    
    @classmethod
    def from_env(cls) -> 'TradingJournalConfig':
        """Create config from environment variables."""
        credentials_file = os.getenv('TRADING_JOURNAL_CREDENTIALS_FILE')
        spreadsheet_id = os.getenv('TRADING_JOURNAL_SPREADSHEET_ID')
        
        if not credentials_file or not spreadsheet_id:
            raise ValueError(
                "Environment variables TRADING_JOURNAL_CREDENTIALS_FILE and "
                "TRADING_JOURNAL_SPREADSHEET_ID must be set"
            )
        
        return cls(
            credentials_file=credentials_file,
            spreadsheet_id=spreadsheet_id,
            database_path=os.getenv('TRADING_JOURNAL_DB_PATH', 'data/trading_journal.db')
        )
