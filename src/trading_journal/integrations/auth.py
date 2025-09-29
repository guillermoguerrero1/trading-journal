"""Authentication handling for Google Sheets integration."""

from typing import Optional
from google.oauth2 import service_account
from googleapiclient.discovery import build
from config.defaults import DEFAULT_SHEETS_CONFIG


class GoogleSheetsAuth:
    """Handles Google Sheets authentication and service creation."""
    
    def __init__(self, credentials_file: str):
        """Initialize with credentials file path."""
        self.credentials_file = credentials_file
        self._service: Optional[object] = None
    
    @property
    def service(self):
        """Get or create Google Sheets service."""
        if self._service is None:
            self._service = self._create_service()
        return self._service
    
    def _create_service(self):
        """Create Google Sheets service with credentials."""
        creds = service_account.Credentials.from_service_account_file(
            self.credentials_file,
            scopes=DEFAULT_SHEETS_CONFIG['scopes']
        )
        return build('sheets', 'v4', credentials=creds)
    
    def test_connection(self, spreadsheet_id: str) -> bool:
        """Test connection to Google Sheets."""
        try:
            service = self.service
            meta = service.spreadsheets().get(
                spreadsheetId=spreadsheet_id, 
                includeGridData=False
            ).execute()
            return True
        except Exception:
            return False

