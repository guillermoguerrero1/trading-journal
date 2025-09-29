"""Default configuration values for Trading Journal."""

# Default database schema
DEFAULT_ACCOUNTS = [
    ('Main Account', 'Individual', 'USD'),
]

# Common instruments to pre-populate
DEFAULT_INSTRUMENTS = [
    # Stocks
    ('AAPL', 'Apple Inc.', 'Stock', 'NASDAQ', 1, 0.01, 1.0, 1.0, None, None, None),
    ('MSFT', 'Microsoft Corporation', 'Stock', 'NASDAQ', 1, 0.01, 1.0, 1.0, None, None, None),
    ('GOOGL', 'Alphabet Inc.', 'Stock', 'NASDAQ', 1, 0.01, 1.0, 1.0, None, None, None),
    ('TSLA', 'Tesla Inc.', 'Stock', 'NASDAQ', 1, 0.01, 1.0, 1.0, None, None, None),
    ('SPY', 'SPDR S&P 500 ETF', 'Stock', 'NYSE', 1, 0.01, 1.0, 1.0, None, None, None),
    
    # Futures - Updated with correct specifications
    ('NQ', 'E-mini NASDAQ-100', 'Futures', 'CME', 20, 0.25, 5.0, 20.0, None, None, None),  # $20 per point, 0.25 tick = $5
    ('ES', 'E-mini S&P 500', 'Futures', 'CME', 50, 0.25, 12.5, 50.0, None, None, None),   # $50 per point, 0.25 tick = $12.5
    ('YM', 'E-mini Dow Jones', 'Futures', 'CME', 5, 1.0, 5.0, 5.0, None, None, None),     # $5 per point, 1.0 tick = $5
    ('RTY', 'E-mini Russell 2000', 'Futures', 'CME', 50, 0.10, 5.0, 50.0, None, None, None),  # $50 per point, 0.10 tick = $5
    ('CL', 'Crude Oil', 'Futures', 'NYMEX', 1000, 0.01, 10.0, 1000.0, None, None, None),  # $1000 per point, 0.01 tick = $10
    ('GC', 'Gold', 'Futures', 'COMEX', 100, 0.10, 10.0, 100.0, None, None, None),        # $100 per point, 0.10 tick = $10
    ('NG', 'Natural Gas', 'Futures', 'NYMEX', 10000, 0.001, 10.0, 10000.0, None, None, None),  # $10000 per point, 0.001 tick = $10
    
    # Options
    ('SPY', 'SPY Options', 'Options', 'NYSE', 100, 0.01, 1.0, 1.0, '2024-12-20', 500.0, 'Call'),
    ('AAPL', 'AAPL Options', 'Options', 'NASDAQ', 100, 0.01, 1.0, 1.0, '2024-12-20', 150.0, 'Put'),
]

# Google Sheets configuration
DEFAULT_SHEETS_CONFIG = {
    'trades_range': 'Trades!A2:L1000',  # Extended to include all columns (A-L)
    'dashboard_range': 'Dashboard!A1:J20',
    'enhanced_dashboard_range': 'Dashboard!A1:Z100',  # Large range for enhanced dashboard
    'default_dashboard_type': 'enhanced',  # 'basic' or 'enhanced'
    'scopes': ['https://www.googleapis.com/auth/spreadsheets']
}

# Database configuration
DEFAULT_DB_CONFIG = {
    'timeout': 30,
    'check_same_thread': False,
    'isolation_level': None
}
