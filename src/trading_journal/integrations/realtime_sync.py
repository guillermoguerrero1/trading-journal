"""Real-time Google Sheets synchronization with advanced features."""

import time
import threading
import sqlite3
import pandas as pd
from typing import Dict, List, Any, Optional, Callable
from datetime import datetime, timedelta
from dataclasses import dataclass
from enum import Enum
import json
import hashlib
from .enhanced_google_sheets import EnhancedGoogleSheetsService
from .auth import GoogleSheetsAuth


class SyncMode(Enum):
    """Synchronization modes."""
    MANUAL = "manual"
    AUTOMATIC = "automatic"
    SCHEDULED = "scheduled"
    WEBHOOK = "webhook"


class SyncStatus(Enum):
    """Sync status indicators."""
    IDLE = "idle"
    SYNCING = "syncing"
    SUCCESS = "success"
    ERROR = "error"
    CONFLICT = "conflict"


@dataclass
class SyncConfig:
    """Configuration for real-time sync."""
    sync_interval: int = 30  # seconds
    auto_resolve_conflicts: bool = True
    backup_before_sync: bool = True
    validate_data: bool = True
    notify_on_errors: bool = True
    max_retry_attempts: int = 3
    retry_delay: int = 5  # seconds


@dataclass
class SyncResult:
    """Result of a sync operation."""
    status: SyncStatus
    timestamp: datetime
    rows_processed: int
    errors: List[str]
    conflicts: List[Dict[str, Any]]
    execution_time: float
    backup_created: bool = False


class RealTimeSyncService:
    """Advanced real-time synchronization service for Google Sheets."""
    
    def __init__(self, credentials_file: str, spreadsheet_id: str, db_path: str, config: Optional[SyncConfig] = None):
        self.credentials_file = credentials_file
        self.spreadsheet_id = spreadsheet_id
        self.db_path = db_path
        self.config = config or SyncConfig()
        
        # Initialize services
        self.enhanced_service = EnhancedGoogleSheetsService(credentials_file, spreadsheet_id)
        self.auth = GoogleSheetsAuth(credentials_file)
        
        # Sync state
        self.current_status = SyncStatus.IDLE
        self.last_sync_time: Optional[datetime] = None
        self.sync_thread: Optional[threading.Thread] = None
        self.is_running = False
        
        # Change tracking
        self.last_db_hash = None
        self.last_sheet_hash = None
        
        # Callbacks
        self.on_sync_start: Optional[Callable] = None
        self.on_sync_complete: Optional[Callable] = None
        self.on_error: Optional[Callable] = None
        self.on_conflict: Optional[Callable] = None
    
    def start_auto_sync(self) -> bool:
        """Start automatic synchronization."""
        if self.is_running:
            print("⚠️ Auto sync is already running")
            return False
        
        self.is_running = True
        self.sync_thread = threading.Thread(target=self._sync_loop, daemon=True)
        self.sync_thread.start()
        
        print(f"🔄 Auto sync started (interval: {self.config.sync_interval}s)")
        return True
    
    def stop_auto_sync(self) -> bool:
        """Stop automatic synchronization."""
        if not self.is_running:
            print("⚠️ Auto sync is not running")
            return False
        
        self.is_running = False
        if self.sync_thread:
            self.sync_thread.join(timeout=10)
        
        print("🛑 Auto sync stopped")
        return True
    
    def sync_now(self, mode: SyncMode = SyncMode.MANUAL) -> SyncResult:
        """Perform immediate synchronization."""
        start_time = time.time()
        self.current_status = SyncStatus.SYNCING
        
        # Trigger callback
        if self.on_sync_start:
            self.on_sync_start(mode)
        
        try:
            # Check for changes
            has_changes = self._detect_changes()
            if not has_changes and mode == SyncMode.AUTOMATIC:
                self.current_status = SyncStatus.IDLE
                return SyncResult(
                    status=SyncStatus.IDLE,
                    timestamp=datetime.now(),
                    rows_processed=0,
                    errors=[],
                    conflicts=[],
                    execution_time=time.time() - start_time
                )
            
            # Create backup if configured
            backup_created = False
            if self.config.backup_before_sync:
                backup_created = self._create_backup()
            
            # Perform sync
            result = self._perform_sync()
            result.execution_time = time.time() - start_time
            result.backup_created = backup_created
            
            # Update status
            self.current_status = result.status
            self.last_sync_time = datetime.now()
            
            # Trigger callback
            if self.on_sync_complete:
                self.on_sync_complete(result)
            
            return result
            
        except Exception as e:
            self.current_status = SyncStatus.ERROR
            error_msg = f"Sync failed: {str(e)}"
            
            # Trigger error callback
            if self.on_error:
                self.on_error(e)
            
            return SyncResult(
                status=SyncStatus.ERROR,
                timestamp=datetime.now(),
                rows_processed=0,
                errors=[error_msg],
                conflicts=[],
                execution_time=time.time() - start_time
            )
    
    def _sync_loop(self) -> None:
        """Main sync loop for automatic synchronization."""
        while self.is_running:
            try:
                self.sync_now(SyncMode.AUTOMATIC)
                time.sleep(self.config.sync_interval)
            except Exception as e:
                if self.on_error:
                    self.on_error(e)
                time.sleep(self.config.retry_delay)
    
    def _detect_changes(self) -> bool:
        """Detect if there are changes that require synchronization."""
        try:
            # Get current database hash
            current_db_hash = self._get_database_hash()
            
            # Get current sheet hash
            current_sheet_hash = self._get_sheet_hash()
            
            # Compare with last known hashes
            db_changed = current_db_hash != self.last_db_hash
            sheet_changed = current_sheet_hash != self.last_sheet_hash
            
            # Update stored hashes
            self.last_db_hash = current_db_hash
            self.last_sheet_hash = current_sheet_hash
            
            return db_changed or sheet_changed
            
        except Exception as e:
            print(f"⚠️ Error detecting changes: {e}")
            return True  # Assume changes if detection fails
    
    def _get_database_hash(self) -> str:
        """Get hash of current database state."""
        conn = sqlite3.connect(self.db_path)
        try:
            # Get all trade data
            trades_df = pd.read_sql_query("""
                SELECT t.*, a.account_name, i.symbol, i.asset_class
                FROM trades t
                JOIN accounts a ON t.account_id = a.account_id
                JOIN instruments i ON t.instrument_id = i.instrument_id
                ORDER BY t.trade_date DESC, t.trade_id DESC
            """, conn)
            
            # Create hash of the data
            data_str = trades_df.to_string()
            return hashlib.md5(data_str.encode()).hexdigest()
            
        finally:
            conn.close()
    
    def _get_sheet_hash(self) -> str:
        """Get hash of current sheet state."""
        try:
            result = self.enhanced_service.service.spreadsheets().values().get(
                spreadsheetId=self.spreadsheet_id,
                range='Trades!A2:L1000'
            ).execute()
            
            values = result.get('values', [])
            data_str = str(values)
            return hashlib.md5(data_str.encode()).hexdigest()
            
        except Exception:
            return ""  # Return empty hash if sheet is inaccessible
    
    def _create_backup(self) -> bool:
        """Create backup of current state."""
        try:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            
            # Backup database
            backup_db_path = f"{self.db_path}.backup_{timestamp}"
            import shutil
            shutil.copy2(self.db_path, backup_db_path)
            
            # Backup sheet data
            self._backup_sheet_data(timestamp)
            
            print(f"✅ Backup created: {timestamp}")
            return True
            
        except Exception as e:
            print(f"⚠️ Backup failed: {e}")
            return False
    
    def _backup_sheet_data(self, timestamp: str) -> None:
        """Backup current sheet data to a backup sheet."""
        try:
            # Create backup sheet
            backup_sheet_name = f"Backup_{timestamp}"
            
            # Add backup sheet
            add_sheet_request = {
                'addSheet': {
                    'properties': {
                        'title': backup_sheet_name,
                        'gridProperties': {
                            'rowCount': 1000,
                            'columnCount': 20
                        }
                    }
                }
            }
            
            self.enhanced_service.service.spreadsheets().batchUpdate(
                spreadsheetId=self.spreadsheet_id,
                body={'requests': [add_sheet_request]}
            ).execute()
            
            # Copy current trades data to backup sheet
            trades_data = self.enhanced_service.service.spreadsheets().values().get(
                spreadsheetId=self.spreadsheet_id,
                range='Trades!A:L'
            ).execute()
            
            values = trades_data.get('values', [])
            if values:
                self.enhanced_service.service.spreadsheets().values().update(
                    spreadsheetId=self.spreadsheet_id,
                    range=f'{backup_sheet_name}!A:L',
                    valueInputOption='RAW',
                    body={'values': values}
                ).execute()
            
        except Exception as e:
            print(f"⚠️ Sheet backup failed: {e}")
    
    def _perform_sync(self) -> SyncResult:
        """Perform the actual synchronization."""
        errors = []
        conflicts = []
        rows_processed = 0
        
        try:
            # Sync from sheets to database with validation
            if self.config.validate_data:
                sync_result = self.enhanced_service.sync_with_validation(self.db_path)
                rows_processed = sync_result.get('valid_rows', 0)
                
                if sync_result.get('validation_errors', 0) > 0:
                    for error in sync_result.get('errors', []):
                        errors.append(f"Row {error['row']}: {', '.join(error['errors'])}")
            else:
                # Simple sync without validation
                from .google_sheets import sync_from_sheets
                rows_processed = sync_from_sheets(
                    self.enhanced_service.service,
                    self.spreadsheet_id,
                    self.db_path
                )
            
            # Sync from database to sheets
            from .google_sheets import sync_to_sheets
            sync_to_sheets(
                self.enhanced_service.service,
                self.spreadsheet_id,
                self.db_path
            )
            
            status = SyncStatus.SUCCESS if not errors else SyncStatus.ERROR
            
            return SyncResult(
                status=status,
                timestamp=datetime.now(),
                rows_processed=rows_processed,
                errors=errors,
                conflicts=conflicts,
                execution_time=0  # Will be set by caller
            )
            
        except Exception as e:
            errors.append(str(e))
            return SyncResult(
                status=SyncStatus.ERROR,
                timestamp=datetime.now(),
                rows_processed=rows_processed,
                errors=errors,
                conflicts=conflicts,
                execution_time=0  # Will be set by caller
            )
    
    def get_sync_status(self) -> Dict[str, Any]:
        """Get current synchronization status."""
        return {
            'status': self.current_status.value,
            'last_sync_time': self.last_sync_time.isoformat() if self.last_sync_time else None,
            'is_running': self.is_running,
            'config': {
                'sync_interval': self.config.sync_interval,
                'auto_resolve_conflicts': self.config.auto_resolve_conflicts,
                'backup_before_sync': self.config.backup_before_sync,
                'validate_data': self.config.validate_data
            }
        }
    
    def set_sync_callbacks(self, 
                          on_start: Optional[Callable] = None,
                          on_complete: Optional[Callable] = None,
                          on_error: Optional[Callable] = None,
                          on_conflict: Optional[Callable] = None) -> None:
        """Set callback functions for sync events."""
        if on_start:
            self.on_sync_start = on_start
        if on_complete:
            self.on_sync_complete = on_complete
        if on_error:
            self.on_error = on_error
        if on_conflict:
            self.on_conflict = on_conflict
    
    def configure_sync(self, **kwargs) -> None:
        """Update sync configuration."""
        for key, value in kwargs.items():
            if hasattr(self.config, key):
                setattr(self.config, key, value)
        
        print(f"✅ Sync configuration updated: {kwargs}")


class WebhookSyncService:
    """Webhook-based synchronization for external triggers."""
    
    def __init__(self, realtime_sync: RealTimeSyncService):
        self.realtime_sync = realtime_sync
        self.webhook_endpoints = {}
    
    def register_webhook(self, endpoint: str, trigger: str) -> None:
        """Register a webhook endpoint for sync triggers."""
        self.webhook_endpoints[endpoint] = trigger
        print(f"🔗 Webhook registered: {endpoint} -> {trigger}")
    
    def trigger_sync(self, source: str = "webhook") -> SyncResult:
        """Trigger sync from webhook."""
        print(f"🎯 Webhook sync triggered from: {source}")
        return self.realtime_sync.sync_now(SyncMode.WEBHOOK)
    
    def get_webhook_status(self) -> Dict[str, Any]:
        """Get webhook configuration status."""
        return {
            'endpoints': list(self.webhook_endpoints.keys()),
            'triggers': list(self.webhook_endpoints.values()),
            'sync_status': self.realtime_sync.get_sync_status()
        }

