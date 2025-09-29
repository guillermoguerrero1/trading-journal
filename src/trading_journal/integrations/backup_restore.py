"""Backup and restore functionality for Google Sheets and database."""

import json
import sqlite3
import pandas as pd
import shutil
import zipfile
import os
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
from dataclasses import dataclass
from enum import Enum
import threading
import time
from .enhanced_google_sheets import EnhancedGoogleSheetsService


class BackupType(Enum):
    """Types of backup operations."""
    FULL = "full"
    INCREMENTAL = "incremental"
    DATABASE_ONLY = "database_only"
    SHEETS_ONLY = "sheets_only"
    SELECTIVE = "selective"


class BackupStatus(Enum):
    """Backup operation status."""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass
class BackupConfig:
    """Configuration for backup operations."""
    backup_directory: str = "backups"
    max_backups: int = 10
    compression: bool = True
    include_sheets: bool = True
    include_database: bool = True
    include_config: bool = True
    auto_backup: bool = True
    auto_backup_interval: int = 3600  # seconds (1 hour)
    retention_days: int = 30


@dataclass
class BackupInfo:
    """Information about a backup."""
    backup_id: str
    backup_type: BackupType
    timestamp: datetime
    status: BackupStatus
    file_path: str
    size_bytes: int
    sheets_count: int
    database_records: int
    description: str = ""
    error_message: str = ""


class BackupManager:
    """Comprehensive backup and restore manager for trading journal."""
    
    def __init__(self, enhanced_service: EnhancedGoogleSheetsService, db_path: str, 
                 config: Optional[BackupConfig] = None):
        self.enhanced_service = enhanced_service
        self.db_path = db_path
        self.config = config or BackupConfig()
        self.backup_history = []
        self.auto_backup_thread = None
        self.is_auto_backup_running = False
        
        # Ensure backup directory exists
        os.makedirs(self.config.backup_directory, exist_ok=True)
        
        # Load backup history
        self._load_backup_history()
    
    def create_backup(self, backup_type: BackupType = BackupType.FULL, 
                     description: str = "") -> BackupInfo:
        """Create a new backup."""
        backup_id = f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        print(f"🔄 Creating {backup_type.value} backup: {backup_id}")
        
        backup_info = BackupInfo(
            backup_id=backup_id,
            backup_type=backup_type,
            timestamp=datetime.now(),
            status=BackupStatus.IN_PROGRESS,
            file_path="",
            size_bytes=0,
            sheets_count=0,
            database_records=0,
            description=description
        )
        
        try:
            # Create backup file path
            backup_filename = f"{backup_id}.zip" if self.config.compression else f"{backup_id}"
            backup_path = os.path.join(self.config.backup_directory, backup_filename)
            
            if self.config.compression:
                backup_info.file_path = self._create_compressed_backup(backup_path, backup_type)
            else:
                backup_info.file_path = self._create_directory_backup(backup_path, backup_type)
            
            # Update backup info
            backup_info.status = BackupStatus.COMPLETED
            backup_info.size_bytes = os.path.getsize(backup_info.file_path)
            backup_info.sheets_count = self._count_sheets()
            backup_info.database_records = self._count_database_records()
            
            # Add to history
            self.backup_history.append(backup_info)
            self._save_backup_history()
            
            print(f"✅ Backup created successfully: {backup_info.file_path}")
            print(f"   Size: {self._format_bytes(backup_info.size_bytes)}")
            print(f"   Sheets: {backup_info.sheets_count}")
            print(f"   Database records: {backup_info.database_records}")
            
            # Cleanup old backups
            self._cleanup_old_backups()
            
            return backup_info
            
        except Exception as e:
            backup_info.status = BackupStatus.FAILED
            backup_info.error_message = str(e)
            self.backup_history.append(backup_info)
            self._save_backup_history()
            
            print(f"❌ Backup failed: {e}")
            return backup_info
    
    def restore_backup(self, backup_id: str, confirm: bool = False) -> bool:
        """Restore from a backup."""
        backup_info = self._find_backup(backup_id)
        if not backup_info:
            print(f"❌ Backup not found: {backup_id}")
            return False
        
        if not confirm:
            response = input(f"⚠️ This will overwrite current data. Continue? (y/N): ")
            if response.lower() != 'y':
                print("❌ Restore cancelled")
                return False
        
        print(f"🔄 Restoring from backup: {backup_id}")
        
        try:
            if self.config.compression:
                self._restore_from_compressed_backup(backup_info)
            else:
                self._restore_from_directory_backup(backup_info)
            
            print(f"✅ Backup restored successfully: {backup_id}")
            return True
            
        except Exception as e:
            print(f"❌ Restore failed: {e}")
            return False
    
    def list_backups(self) -> List[BackupInfo]:
        """List all available backups."""
        return sorted(self.backup_history, key=lambda x: x.timestamp, reverse=True)
    
    def delete_backup(self, backup_id: str) -> bool:
        """Delete a backup."""
        backup_info = self._find_backup(backup_id)
        if not backup_info:
            print(f"❌ Backup not found: {backup_id}")
            return False
        
        try:
            if os.path.exists(backup_info.file_path):
                os.remove(backup_info.file_path)
            
            self.backup_history.remove(backup_info)
            self._save_backup_history()
            
            print(f"✅ Backup deleted: {backup_id}")
            return True
            
        except Exception as e:
            print(f"❌ Delete failed: {e}")
            return False
    
    def start_auto_backup(self) -> bool:
        """Start automatic backup service."""
        if self.is_auto_backup_running:
            print("⚠️ Auto backup already running")
            return False
        
        if not self.config.auto_backup:
            print("⚠️ Auto backup is disabled in configuration")
            return False
        
        self.is_auto_backup_running = True
        self.auto_backup_thread = threading.Thread(
            target=self._auto_backup_loop,
            daemon=True
        )
        self.auto_backup_thread.start()
        
        print(f"🔄 Auto backup started (interval: {self.config.auto_backup_interval}s)")
        return True
    
    def stop_auto_backup(self) -> bool:
        """Stop automatic backup service."""
        if not self.is_auto_backup_running:
            print("⚠️ Auto backup not running")
            return False
        
        self.is_auto_backup_running = False
        if self.auto_backup_thread:
            self.auto_backup_thread.join(timeout=10)
        
        print("🛑 Auto backup stopped")
        return True
    
    def _create_compressed_backup(self, backup_path: str, backup_type: BackupType) -> str:
        """Create a compressed backup."""
        with zipfile.ZipFile(backup_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            # Add database
            if self.config.include_database and backup_type in [BackupType.FULL, BackupType.DATABASE_ONLY]:
                zipf.write(self.db_path, 'database/trading_journal.db')
            
            # Add sheets data
            if self.config.include_sheets and backup_type in [BackupType.FULL, BackupType.SHEETS_ONLY]:
                sheets_data = self._export_all_sheets_data()
                for sheet_name, data in sheets_data.items():
                    zipf.writestr(f'sheets/{sheet_name}.json', json.dumps(data))
            
            # Add configuration
            if self.config.include_config:
                config_data = self._export_configuration()
                zipf.writestr('config/settings.json', json.dumps(config_data))
            
            # Add backup metadata
            metadata = {
                'backup_type': backup_type.value,
                'timestamp': datetime.now().isoformat(),
                'database_path': self.db_path,
                'spreadsheet_id': self.enhanced_service.spreadsheet_id
            }
            zipf.writestr('metadata.json', json.dumps(metadata))
        
        return backup_path
    
    def _create_directory_backup(self, backup_path: str, backup_type: BackupType) -> str:
        """Create a directory-based backup."""
        os.makedirs(backup_path, exist_ok=True)
        
        # Copy database
        if self.config.include_database and backup_type in [BackupType.FULL, BackupType.DATABASE_ONLY]:
            db_backup_path = os.path.join(backup_path, 'trading_journal.db')
            shutil.copy2(self.db_path, db_backup_path)
        
        # Export sheets data
        if self.config.include_sheets and backup_type in [BackupType.FULL, BackupType.SHEETS_ONLY]:
            sheets_dir = os.path.join(backup_path, 'sheets')
            os.makedirs(sheets_dir, exist_ok=True)
            
            sheets_data = self._export_all_sheets_data()
            for sheet_name, data in sheets_data.items():
                sheet_file = os.path.join(sheets_dir, f'{sheet_name}.json')
                with open(sheet_file, 'w') as f:
                    json.dump(data, f, indent=2)
        
        # Export configuration
        if self.config.include_config:
            config_dir = os.path.join(backup_path, 'config')
            os.makedirs(config_dir, exist_ok=True)
            
            config_data = self._export_configuration()
            config_file = os.path.join(config_dir, 'settings.json')
            with open(config_file, 'w') as f:
                json.dump(config_data, f, indent=2)
        
        # Save metadata
        metadata = {
            'backup_type': backup_type.value,
            'timestamp': datetime.now().isoformat(),
            'database_path': self.db_path,
            'spreadsheet_id': self.enhanced_service.spreadsheet_id
        }
        metadata_file = os.path.join(backup_path, 'metadata.json')
        with open(metadata_file, 'w') as f:
            json.dump(metadata, f, indent=2)
        
        return backup_path
    
    def _restore_from_compressed_backup(self, backup_info: BackupInfo) -> None:
        """Restore from a compressed backup."""
        with zipfile.ZipFile(backup_info.file_path, 'r') as zipf:
            # Restore database
            if 'database/trading_journal.db' in zipf.namelist():
                db_data = zipf.read('database/trading_journal.db')
                with open(self.db_path, 'wb') as f:
                    f.write(db_data)
                print("✅ Database restored")
            
            # Restore sheets data
            sheets_files = [f for f in zipf.namelist() if f.startswith('sheets/') and f.endswith('.json')]
            for sheet_file in sheets_files:
                sheet_data = json.loads(zipf.read(sheet_file))
                sheet_name = os.path.basename(sheet_file).replace('.json', '')
                self._import_sheet_data(sheet_name, sheet_data)
                print(f"✅ Sheet restored: {sheet_name}")
            
            # Restore configuration (optional)
            if 'config/settings.json' in zipf.namelist():
                config_data = json.loads(zipf.read('config/settings.json'))
                print("✅ Configuration restored (manual import required)")
    
    def _restore_from_directory_backup(self, backup_info: BackupInfo) -> None:
        """Restore from a directory backup."""
        backup_dir = backup_info.file_path
        
        # Restore database
        db_backup_path = os.path.join(backup_dir, 'trading_journal.db')
        if os.path.exists(db_backup_path):
            shutil.copy2(db_backup_path, self.db_path)
            print("✅ Database restored")
        
        # Restore sheets data
        sheets_dir = os.path.join(backup_dir, 'sheets')
        if os.path.exists(sheets_dir):
            for sheet_file in os.listdir(sheets_dir):
                if sheet_file.endswith('.json'):
                    sheet_name = sheet_file.replace('.json', '')
                    sheet_path = os.path.join(sheets_dir, sheet_file)
                    
                    with open(sheet_path, 'r') as f:
                        sheet_data = json.load(f)
                    
                    self._import_sheet_data(sheet_name, sheet_data)
                    print(f"✅ Sheet restored: {sheet_name}")
        
        # Restore configuration (optional)
        config_file = os.path.join(backup_dir, 'config', 'settings.json')
        if os.path.exists(config_file):
            print("✅ Configuration restored (manual import required)")
    
    def _export_all_sheets_data(self) -> Dict[str, Any]:
        """Export all sheets data from Google Sheets."""
        sheets_data = {}
        
        try:
            # Get spreadsheet info
            spreadsheet = self.enhanced_service.service.spreadsheets().get(
                spreadsheetId=self.enhanced_service.spreadsheet_id
            ).execute()
            
            for sheet in spreadsheet.get('sheets', []):
                sheet_name = sheet['properties']['title']
                
                # Get sheet data
                result = self.enhanced_service.service.spreadsheets().values().get(
                    spreadsheetId=self.enhanced_service.spreadsheet_id,
                    range=f'{sheet_name}!A:Z'
                ).execute()
                
                values = result.get('values', [])
                sheets_data[sheet_name] = {
                    'values': values,
                    'properties': sheet['properties']
                }
                
        except Exception as e:
            print(f"⚠️ Error exporting sheets: {e}")
        
        return sheets_data
    
    def _import_sheet_data(self, sheet_name: str, sheet_data: Dict[str, Any]) -> None:
        """Import data to a Google Sheet."""
        try:
            # Ensure sheet exists
            self._ensure_sheet_exists(sheet_name)
            
            # Clear existing data
            self.enhanced_service._clear_sheet_range(f'{sheet_name}!A:Z')
            
            # Import new data
            values = sheet_data.get('values', [])
            if values:
                self.enhanced_service._update_sheet_range(
                    f'{sheet_name}!A:Z',
                    values
                )
            
        except Exception as e:
            print(f"⚠️ Error importing sheet {sheet_name}: {e}")
    
    def _export_configuration(self) -> Dict[str, Any]:
        """Export current configuration."""
        return {
            'credentials_file': self.enhanced_service.credentials_file,
            'spreadsheet_id': self.enhanced_service.spreadsheet_id,
            'backup_config': {
                'backup_directory': self.config.backup_directory,
                'max_backups': self.config.max_backups,
                'compression': self.config.compression,
                'auto_backup': self.config.auto_backup,
                'auto_backup_interval': self.config.auto_backup_interval,
                'retention_days': self.config.retention_days
            },
            'export_timestamp': datetime.now().isoformat()
        }
    
    def _count_sheets(self) -> int:
        """Count number of sheets in spreadsheet."""
        try:
            spreadsheet = self.enhanced_service.service.spreadsheets().get(
                spreadsheetId=self.enhanced_service.spreadsheet_id
            ).execute()
            return len(spreadsheet.get('sheets', []))
        except:
            return 0
    
    def _count_database_records(self) -> int:
        """Count records in database."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM trades")
            count = cursor.fetchone()[0]
            conn.close()
            return count
        except:
            return 0
    
    def _find_backup(self, backup_id: str) -> Optional[BackupInfo]:
        """Find backup by ID."""
        for backup in self.backup_history:
            if backup.backup_id == backup_id:
                return backup
        return None
    
    def _cleanup_old_backups(self) -> None:
        """Remove old backups based on retention policy."""
        cutoff_date = datetime.now() - timedelta(days=self.config.retention_days)
        
        # Remove old backups
        backups_to_remove = []
        for backup in self.backup_history:
            if backup.timestamp < cutoff_date:
                backups_to_remove.append(backup)
        
        for backup in backups_to_remove:
            try:
                if os.path.exists(backup.file_path):
                    os.remove(backup.file_path)
                self.backup_history.remove(backup)
                print(f"🗑️ Removed old backup: {backup.backup_id}")
            except Exception as e:
                print(f"⚠️ Error removing old backup {backup.backup_id}: {e}")
        
        # Limit number of backups
        if len(self.backup_history) > self.config.max_backups:
            # Sort by timestamp and remove oldest
            self.backup_history.sort(key=lambda x: x.timestamp)
            while len(self.backup_history) > self.config.max_backups:
                backup = self.backup_history.pop(0)
                try:
                    if os.path.exists(backup.file_path):
                        os.remove(backup.file_path)
                    print(f"🗑️ Removed excess backup: {backup.backup_id}")
                except Exception as e:
                    print(f"⚠️ Error removing excess backup {backup.backup_id}: {e}")
        
        self._save_backup_history()
    
    def _auto_backup_loop(self) -> None:
        """Auto backup loop."""
        while self.is_auto_backup_running:
            try:
                self.create_backup(BackupType.INCREMENTAL, "Auto backup")
                time.sleep(self.config.auto_backup_interval)
            except Exception as e:
                print(f"⚠️ Auto backup error: {e}")
                time.sleep(300)  # Wait 5 minutes before retrying
    
    def _load_backup_history(self) -> None:
        """Load backup history from file."""
        history_file = os.path.join(self.config.backup_directory, 'backup_history.json')
        
        try:
            if os.path.exists(history_file):
                with open(history_file, 'r') as f:
                    history_data = json.load(f)
                
                self.backup_history = []
                for item in history_data:
                    backup = BackupInfo(
                        backup_id=item['backup_id'],
                        backup_type=BackupType(item['backup_type']),
                        timestamp=datetime.fromisoformat(item['timestamp']),
                        status=BackupStatus(item['status']),
                        file_path=item['file_path'],
                        size_bytes=item['size_bytes'],
                        sheets_count=item['sheets_count'],
                        database_records=item['database_records'],
                        description=item.get('description', ''),
                        error_message=item.get('error_message', '')
                    )
                    self.backup_history.append(backup)
        except Exception as e:
            print(f"⚠️ Error loading backup history: {e}")
    
    def _save_backup_history(self) -> None:
        """Save backup history to file."""
        history_file = os.path.join(self.config.backup_directory, 'backup_history.json')
        
        try:
            history_data = []
            for backup in self.backup_history:
                history_data.append({
                    'backup_id': backup.backup_id,
                    'backup_type': backup.backup_type.value,
                    'timestamp': backup.timestamp.isoformat(),
                    'status': backup.status.value,
                    'file_path': backup.file_path,
                    'size_bytes': backup.size_bytes,
                    'sheets_count': backup.sheets_count,
                    'database_records': backup.database_records,
                    'description': backup.description,
                    'error_message': backup.error_message
                })
            
            with open(history_file, 'w') as f:
                json.dump(history_data, f, indent=2)
                
        except Exception as e:
            print(f"⚠️ Error saving backup history: {e}")
    
    def _ensure_sheet_exists(self, sheet_name: str) -> None:
        """Ensure a sheet exists."""
        try:
            spreadsheet = self.enhanced_service.service.spreadsheets().get(
                spreadsheetId=self.enhanced_service.spreadsheet_id
            ).execute()
            existing_sheets = [sheet['properties']['title'] for sheet in spreadsheet.get('sheets', [])]
            
            if sheet_name not in existing_sheets:
                add_sheet_request = {
                    'addSheet': {
                        'properties': {
                            'title': sheet_name,
                            'gridProperties': {
                                'rowCount': 1000,
                                'columnCount': 20
                            }
                        }
                    }
                }
                
                self.enhanced_service.service.spreadsheets().batchUpdate(
                    spreadsheetId=self.enhanced_service.spreadsheet_id,
                    body={'requests': [add_sheet_request]}
                ).execute()
        except Exception as e:
            print(f"⚠️ Error ensuring sheet exists {sheet_name}: {e}")
    
    def _format_bytes(self, bytes_value: int) -> str:
        """Format bytes into human readable string."""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if bytes_value < 1024.0:
                return f"{bytes_value:.1f} {unit}"
            bytes_value /= 1024.0
        return f"{bytes_value:.1f} TB"
    
    def get_backup_summary(self) -> Dict[str, Any]:
        """Get summary of backup system."""
        total_size = sum(backup.size_bytes for backup in self.backup_history)
        successful_backups = len([b for b in self.backup_history if b.status == BackupStatus.COMPLETED])
        
        return {
            'total_backups': len(self.backup_history),
            'successful_backups': successful_backups,
            'total_size': self._format_bytes(total_size),
            'auto_backup_running': self.is_auto_backup_running,
            'backup_directory': self.config.backup_directory,
            'max_backups': self.config.max_backups,
            'retention_days': self.config.retention_days
        }

