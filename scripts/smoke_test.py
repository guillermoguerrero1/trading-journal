import os
import sys
import traceback
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.trading_journal import TradingJournal
from config.settings import TradingJournalConfig

print('Starting smoke test...')

try:
    # Load configuration
    config = TradingJournalConfig.from_legacy_config()
    print('Credentials file exists:', os.path.exists(config.credentials_file))
    print('Database path:', config.database_path)

    # Instantiate (this will call init_database)
    tj = TradingJournal(config.credentials_file, config.spreadsheet_id, config.database_path)
    print('TradingJournal instantiated successfully')

    # Try a read-only fetch of spreadsheet metadata
    try:
        service = tj.service
        meta = service.spreadsheets().get(spreadsheetId=config.spreadsheet_id, includeGridData=False).execute()
        sheets = [s.get('properties', {}).get('title') for s in meta.get('sheets', [])]
        print('Spreadsheet access: OK; sheets:', sheets)
    except Exception as e:
        print('Spreadsheet access failed:', type(e).__name__, str(e))

except Exception as e:
    print('Error instantiating TradingJournal:')
    traceback.print_exc()

print('Smoke test finished')
