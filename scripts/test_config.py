# test_config.py
try:
    from config import CREDENTIALS_FILE, SPREADSHEET_ID
    print("✅ Config imported successfully!")
    print(f"Credentials file: {CREDENTIALS_FILE}")
    print(f"Spreadsheet ID: {SPREADSHEET_ID}")
except ImportError as e:
    print(f"❌ Import error: {e}")