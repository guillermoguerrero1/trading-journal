"""Core TradingJournal class - main entry point."""

from typing import Optional
from .database import init_database, add_trade, get_positions, get_trade_history, run_migrations
from .integrations import GoogleSheetsAuth, sync_to_sheets, sync_from_sheets
from .analytics import update_dashboard, update_enhanced_dashboard
from config.settings import TradingJournalConfig


class TradingJournal:
    """Main TradingJournal class that orchestrates all functionality."""

    def __init__(
        self,
        credentials_file: Optional[str] = None,
        spreadsheet_id: Optional[str] = None,
        db_path: Optional[str] = None,
        *args,
        **kwargs,
    ) -> None:
        """Initialize TradingJournal with configuration."""
        
        # Support legacy positional form: (credentials_file, spreadsheet_id, db_path)
        if args:
            if len(args) >= 1 and credentials_file is None:
                credentials_file = args[0]
            if len(args) >= 2 and spreadsheet_id is None:
                spreadsheet_id = args[1]
            if len(args) >= 3 and db_path is None:
                db_path = args[2]

        # Create configuration
        if credentials_file and spreadsheet_id:
            self.config = TradingJournalConfig(
                credentials_file=credentials_file,
                spreadsheet_id=spreadsheet_id,
                database_path=db_path or 'data/trading_journal.db'
            )
        else:
            # Try to load from legacy config
            try:
                self.config = TradingJournalConfig.from_legacy_config()
            except ImportError:
                raise ValueError(
                    "Must provide credentials_file and spreadsheet_id, or have legacy config.py"
                )

        # Initialize authentication
        self.auth = GoogleSheetsAuth(self.config.credentials_file)
        self.service = self.auth.service

        # Initialize database
        init_database(self.config.database_path)
        run_migrations(self.config.database_path)

    # Database operations
    def add_trade(
        self, 
        account_name: str, 
        symbol: str, 
        trade_type: str, 
        quantity: float, 
        price: float, 
        commission: float = 0, 
        trade_date: Optional[str] = None, 
        notes: str = ''
    ) -> None:
        """Add a new trade to the database."""
        return add_trade(
            self.config.database_path, 
            account_name, 
            symbol, 
            trade_type, 
            quantity, 
            price, 
            commission, 
            trade_date, 
            notes
        )

    def get_positions(self):
        """Get current positions from the database."""
        return get_positions(self.config.database_path)

    def get_trade_history(self):
        """Get complete trade history from the database."""
        return get_trade_history(self.config.database_path)

    # Google Sheets operations
    def sync_to_sheets(self) -> None:
        """Sync trades from database to Google Sheets."""
        if not self.service or not self.config.spreadsheet_id:
            raise ValueError('Service or spreadsheet_id not configured')
        return sync_to_sheets(self.service, self.config.spreadsheet_id, self.config.database_path)

    def sync_from_sheets(self) -> int:
        """Sync trades from Google Sheets to database."""
        if not self.service or not self.config.spreadsheet_id:
            raise ValueError('Service or spreadsheet_id not configured')
        return sync_from_sheets(self.service, self.config.spreadsheet_id, self.config.database_path)

    def sync_from_sheets_with_dashboard(self) -> int:
        """Sync trades from Google Sheets and update enhanced dashboard."""
        trade_count = self.sync_from_sheets()
        self.update_enhanced_dashboard()
        return trade_count

    def update_dashboard(self) -> None:
        """Update dashboard in Google Sheets with current positions and P&L."""
        if not self.service or not self.config.spreadsheet_id:
            raise ValueError('Service or spreadsheet_id not configured')
        return update_dashboard(self.service, self.config.spreadsheet_id, self.config.database_path)

    def update_enhanced_dashboard(self) -> None:
        """Update enhanced dashboard in Google Sheets with comprehensive analytics."""
        if not self.service or not self.config.spreadsheet_id:
            raise ValueError('Service or spreadsheet_id not configured')
        return update_enhanced_dashboard(self.service, self.config.spreadsheet_id, self.config.database_path)

    def test_connection(self) -> bool:
        """Test connection to Google Sheets."""
        return self.auth.test_connection(self.config.spreadsheet_id)
