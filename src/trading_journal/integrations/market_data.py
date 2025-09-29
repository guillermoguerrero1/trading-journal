"""Market data integration for real-time prices and market information."""

import requests
import json
import time
import sqlite3
import pandas as pd
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
from dataclasses import dataclass
from enum import Enum
import threading
from .enhanced_google_sheets import EnhancedGoogleSheetsService


class MarketDataSource(Enum):
    """Available market data sources."""
    ALPHA_VANTAGE = "alpha_vantage"
    YAHOO_FINANCE = "yahoo_finance"
    IEX_CLOUD = "iex_cloud"
    POLYGON = "polygon"
    MOCK = "mock"


class DataType(Enum):
    """Types of market data."""
    STOCK_PRICE = "stock_price"
    FUTURES_PRICE = "futures_price"
    OPTIONS_PRICE = "options_price"
    FOREX_RATE = "forex_rate"
    CRYPTO_PRICE = "crypto_price"
    NEWS = "news"
    EARNINGS = "earnings"


@dataclass
class MarketData:
    """Market data structure."""
    symbol: str
    data_type: DataType
    price: float
    change: float
    change_percent: float
    volume: int
    timestamp: datetime
    source: MarketDataSource
    additional_data: Dict[str, Any] = None


@dataclass
class PriceAlert:
    """Price alert configuration."""
    symbol: str
    target_price: float
    condition: str  # 'above', 'below', 'cross_up', 'cross_down'
    is_active: bool = True
    created_at: datetime = None
    triggered_at: Optional[datetime] = None


class MarketDataProvider:
    """Base class for market data providers."""
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key
        self.base_url = ""
        self.rate_limit_delay = 1  # seconds between requests
    
    def get_stock_price(self, symbol: str) -> Optional[MarketData]:
        """Get current stock price."""
        raise NotImplementedError
    
    def get_futures_price(self, symbol: str) -> Optional[MarketData]:
        """Get current futures price."""
        raise NotImplementedError
    
    def get_options_data(self, symbol: str, expiration: str, strike: float, option_type: str) -> Optional[MarketData]:
        """Get options data."""
        raise NotImplementedError
    
    def get_batch_prices(self, symbols: List[str]) -> List[MarketData]:
        """Get multiple prices in one request."""
        raise NotImplementedError


class AlphaVantageProvider(MarketDataProvider):
    """Alpha Vantage API provider."""
    
    def __init__(self, api_key: str):
        super().__init__(api_key)
        self.base_url = "https://www.alphavantage.co/query"
    
    def get_stock_price(self, symbol: str) -> Optional[MarketData]:
        """Get current stock price from Alpha Vantage."""
        try:
            params = {
                'function': 'GLOBAL_QUOTE',
                'symbol': symbol,
                'apikey': self.api_key
            }
            
            response = requests.get(self.base_url, params=params, timeout=10)
            data = response.json()
            
            if 'Global Quote' in data:
                quote = data['Global Quote']
                return MarketData(
                    symbol=symbol,
                    data_type=DataType.STOCK_PRICE,
                    price=float(quote['05. price']),
                    change=float(quote['09. change']),
                    change_percent=float(quote['10. change percent'].replace('%', '')),
                    volume=int(quote['06. volume']),
                    timestamp=datetime.now(),
                    source=MarketDataSource.ALPHA_VANTAGE,
                    additional_data=quote
                )
            
            return None
            
        except Exception as e:
            print(f"⚠️ Alpha Vantage error for {symbol}: {e}")
            return None
    
    def get_batch_prices(self, symbols: List[str]) -> List[MarketData]:
        """Get multiple prices (Alpha Vantage doesn't support batch, so we'll call individually)."""
        prices = []
        for symbol in symbols:
            price_data = self.get_stock_price(symbol)
            if price_data:
                prices.append(price_data)
            time.sleep(self.rate_limit_delay)  # Respect rate limits
        return prices


class YahooFinanceProvider(MarketDataProvider):
    """Yahoo Finance provider (unofficial API)."""
    
    def __init__(self, api_key: Optional[str] = None):
        super().__init__(api_key)
        self.base_url = "https://query1.finance.yahoo.com/v8/finance/chart"
    
    def get_stock_price(self, symbol: str) -> Optional[MarketData]:
        """Get current stock price from Yahoo Finance."""
        try:
            url = f"{self.base_url}/{symbol}"
            response = requests.get(url, timeout=10)
            data = response.json()
            
            if 'chart' in data and 'result' in data['chart'] and data['chart']['result']:
                result = data['chart']['result'][0]
                meta = result['meta']
                quote = result['indicators']['quote'][0]
                
                current_price = meta['regularMarketPrice']
                previous_close = meta['previousClose']
                change = current_price - previous_close
                change_percent = (change / previous_close) * 100
                
                return MarketData(
                    symbol=symbol,
                    data_type=DataType.STOCK_PRICE,
                    price=current_price,
                    change=change,
                    change_percent=change_percent,
                    volume=meta.get('regularMarketVolume', 0),
                    timestamp=datetime.now(),
                    source=MarketDataSource.YAHOO_FINANCE,
                    additional_data=meta
                )
            
            return None
            
        except Exception as e:
            print(f"⚠️ Yahoo Finance error for {symbol}: {e}")
            return None
    
    def get_batch_prices(self, symbols: List[str]) -> List[MarketData]:
        """Get multiple prices from Yahoo Finance."""
        try:
            symbols_str = ','.join(symbols)
            url = f"{self.base_url}/{symbols_str}"
            response = requests.get(url, timeout=10)
            data = response.json()
            
            prices = []
            if 'chart' in data and 'result' in data['chart']:
                for result in data['chart']['result']:
                    meta = result['meta']
                    symbol = meta['symbol']
                    current_price = meta['regularMarketPrice']
                    previous_close = meta['previousClose']
                    change = current_price - previous_close
                    change_percent = (change / previous_close) * 100
                    
                    prices.append(MarketData(
                        symbol=symbol,
                        data_type=DataType.STOCK_PRICE,
                        price=current_price,
                        change=change,
                        change_percent=change_percent,
                        volume=meta.get('regularMarketVolume', 0),
                        timestamp=datetime.now(),
                        source=MarketDataSource.YAHOO_FINANCE,
                        additional_data=meta
                    ))
            
            return prices
            
        except Exception as e:
            print(f"⚠️ Yahoo Finance batch error: {e}")
            return []


class MockProvider(MarketDataProvider):
    """Mock provider for testing and demonstration."""
    
    def __init__(self):
        super().__init__()
        self.base_url = "mock"
    
    def get_stock_price(self, symbol: str) -> Optional[MarketData]:
        """Generate mock stock price data."""
        import random
        
        # Generate realistic-looking mock data
        base_price = random.uniform(50, 500)
        change = random.uniform(-10, 10)
        change_percent = (change / base_price) * 100
        
        return MarketData(
            symbol=symbol,
            data_type=DataType.STOCK_PRICE,
            price=round(base_price, 2),
            change=round(change, 2),
            change_percent=round(change_percent, 2),
            volume=random.randint(100000, 5000000),
            timestamp=datetime.now(),
            source=MarketDataSource.MOCK,
            additional_data={'mock': True}
        )
    
    def get_futures_price(self, symbol: str) -> Optional[MarketData]:
        """Generate mock futures price data."""
        import random
        
        base_price = random.uniform(1000, 5000)
        change = random.uniform(-50, 50)
        change_percent = (change / base_price) * 100
        
        return MarketData(
            symbol=symbol,
            data_type=DataType.FUTURES_PRICE,
            price=round(base_price, 2),
            change=round(change, 2),
            change_percent=round(change_percent, 2),
            volume=random.randint(10000, 100000),
            timestamp=datetime.now(),
            source=MarketDataSource.MOCK,
            additional_data={'mock': True, 'futures': True}
        )
    
    def get_options_data(self, symbol: str, expiration: str, strike: float, option_type: str) -> Optional[MarketData]:
        """Generate mock options data."""
        import random
        
        # Simple options pricing (would be more complex in reality)
        base_price = random.uniform(0.5, 50)
        change = random.uniform(-2, 2)
        change_percent = (change / base_price) * 100 if base_price > 0 else 0
        
        return MarketData(
            symbol=f"{symbol} {expiration} {strike} {option_type}",
            data_type=DataType.OPTIONS_PRICE,
            price=round(base_price, 2),
            change=round(change, 2),
            change_percent=round(change_percent, 2),
            volume=random.randint(100, 10000),
            timestamp=datetime.now(),
            source=MarketDataSource.MOCK,
            additional_data={
                'mock': True,
                'options': True,
                'expiration': expiration,
                'strike': strike,
                'option_type': option_type
            }
        )
    
    def get_batch_prices(self, symbols: List[str]) -> List[MarketData]:
        """Generate mock batch price data."""
        prices = []
        for symbol in symbols:
            price_data = self.get_stock_price(symbol)
            if price_data:
                prices.append(price_data)
        return prices


class MarketDataManager:
    """Manager for market data integration with Google Sheets."""
    
    def __init__(self, enhanced_service: EnhancedGoogleSheetsService, db_path: str, 
                 provider: MarketDataProvider = None, api_key: str = None):
        self.enhanced_service = enhanced_service
        self.db_path = db_path
        self.provider = provider or MockProvider()  # Default to mock for demo
        self.api_key = api_key
        self.price_alerts = []
        self.is_updating = False
        self.update_thread = None
        self.last_update_time = None
    
    def setup_market_data_sheet(self) -> Dict[str, Any]:
        """Setup market data sheet in Google Sheets."""
        print("📊 Setting up market data sheet...")
        
        sheet_name = "Market_Data"
        self._ensure_sheet_exists(sheet_name)
        
        headers = [
            ['Market Data Dashboard'],
            ['Last Updated: ' + datetime.now().strftime('%Y-%m-%d %H:%M:%S')],
            [''],
            ['Real-time Prices'],
            ['Symbol', 'Asset Class', 'Current Price', 'Change', 'Change %', 'Volume', 'Last Updated', 'Source'],
            [''],
            ['Price Alerts'],
            ['Symbol', 'Target Price', 'Condition', 'Current Price', 'Status', 'Triggered'],
            [''],
            ['Market Summary'],
            ['Metric', 'Value'],
            ['Total Symbols Tracked', '=COUNTA(A5:A1000)'],
            ['Active Alerts', '=COUNTIF(E9:E1000,"Active")'],
            ['Last Update', '=NOW()'],
            ['Update Frequency', '30 seconds']
        ]
        
        self.enhanced_service._update_sheet_range(f'{sheet_name}!A1:H{len(headers)}', headers)
        
        return {
            'sheet_name': sheet_name,
            'status': 'success'
        }
    
    def update_portfolio_prices(self) -> Dict[str, Any]:
        """Update prices for all portfolio positions."""
        print("🔄 Updating portfolio prices...")
        
        # Get portfolio symbols from database
        symbols = self._get_portfolio_symbols()
        
        if not symbols:
            return {'status': 'no_positions', 'updated': 0}
        
        # Get current prices
        prices = self.provider.get_batch_prices(symbols)
        
        # Update database with new prices
        updated_count = self._update_database_prices(prices)
        
        # Update Google Sheets
        self._update_sheets_with_prices(prices)
        
        # Check price alerts
        triggered_alerts = self._check_price_alerts(prices)
        
        self.last_update_time = datetime.now()
        
        return {
            'status': 'success',
            'symbols_updated': len(prices),
            'database_updated': updated_count,
            'alerts_triggered': len(triggered_alerts),
            'last_update': self.last_update_time.isoformat()
        }
    
    def start_real_time_updates(self, interval: int = 30) -> bool:
        """Start real-time price updates."""
        if self.is_updating:
            print("⚠️ Real-time updates already running")
            return False
        
        self.is_updating = True
        self.update_thread = threading.Thread(
            target=self._update_loop, 
            args=(interval,),
            daemon=True
        )
        self.update_thread.start()
        
        print(f"🔄 Real-time updates started (interval: {interval}s)")
        return True
    
    def stop_real_time_updates(self) -> bool:
        """Stop real-time price updates."""
        if not self.is_updating:
            print("⚠️ Real-time updates not running")
            return False
        
        self.is_updating = False
        if self.update_thread:
            self.update_thread.join(timeout=10)
        
        print("🛑 Real-time updates stopped")
        return True
    
    def add_price_alert(self, symbol: str, target_price: float, condition: str) -> bool:
        """Add a price alert."""
        alert = PriceAlert(
            symbol=symbol,
            target_price=target_price,
            condition=condition,
            created_at=datetime.now()
        )
        
        self.price_alerts.append(alert)
        
        # Update Google Sheets with new alert
        self._update_alerts_in_sheets()
        
        print(f"✅ Price alert added: {symbol} {condition} {target_price}")
        return True
    
    def remove_price_alert(self, symbol: str, target_price: float) -> bool:
        """Remove a price alert."""
        for i, alert in enumerate(self.price_alerts):
            if alert.symbol == symbol and alert.target_price == target_price:
                del self.price_alerts[i]
                self._update_alerts_in_sheets()
                print(f"✅ Price alert removed: {symbol} {target_price}")
                return True
        
        print(f"⚠️ Price alert not found: {symbol} {target_price}")
        return False
    
    def _get_portfolio_symbols(self) -> List[str]:
        """Get unique symbols from portfolio positions."""
        conn = sqlite3.connect(self.db_path)
        
        try:
            query = """
                SELECT DISTINCT i.symbol
                FROM trades t
                JOIN instruments i ON t.instrument_id = i.instrument_id
                WHERE i.symbol IS NOT NULL
                ORDER BY i.symbol
            """
            
            df = pd.read_sql_query(query, conn)
            return df['symbol'].tolist()
            
        finally:
            conn.close()
    
    def _update_database_prices(self, prices: List[MarketData]) -> int:
        """Update database with new prices."""
        conn = sqlite3.connect(self.db_path)
        
        try:
            cursor = conn.cursor()
            updated_count = 0
            
            for price_data in prices:
                # Update or insert price data
                cursor.execute('''
                    INSERT OR REPLACE INTO market_prices 
                    (symbol, price, change, change_percent, volume, timestamp, source)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (
                    price_data.symbol,
                    price_data.price,
                    price_data.change,
                    price_data.change_percent,
                    price_data.volume,
                    price_data.timestamp.isoformat(),
                    price_data.source.value
                ))
                updated_count += 1
            
            conn.commit()
            return updated_count
            
        except Exception as e:
            print(f"⚠️ Database update error: {e}")
            return 0
        finally:
            conn.close()
    
    def _update_sheets_with_prices(self, prices: List[MarketData]) -> None:
        """Update Google Sheets with current prices."""
        sheet_name = "Market_Data"
        
        try:
            # Prepare price data
            price_data = []
            for price in prices:
                price_data.append([
                    price.symbol,
                    self._get_asset_class(price.symbol),
                    str(round(price.price, 2)),
                    str(round(price.change, 2)),
                    str(round(price.change_percent, 2)),
                    str(price.volume),
                    price.timestamp.strftime('%H:%M:%S'),
                    price.source.value
                ])
            
            # Update the sheet
            if price_data:
                self.enhanced_service._update_sheet_range(
                    f'{sheet_name}!A5:H{len(price_data) + 4}',
                    price_data
                )
            
            # Update last updated timestamp
            self.enhanced_service._update_sheet_range(
                f'{sheet_name}!B2',
                [['Last Updated: ' + datetime.now().strftime('%Y-%m-%d %H:%M:%S')]]
            )
            
        except Exception as e:
            print(f"⚠️ Sheets update error: {e}")
    
    def _check_price_alerts(self, prices: List[MarketData]) -> List[PriceAlert]:
        """Check if any price alerts have been triggered."""
        triggered_alerts = []
        
        for alert in self.price_alerts:
            if not alert.is_active or alert.triggered_at:
                continue
            
            # Find current price for this symbol
            current_price = None
            for price in prices:
                if price.symbol == alert.symbol:
                    current_price = price.price
                    break
            
            if current_price is None:
                continue
            
            # Check alert condition
            triggered = False
            if alert.condition == 'above' and current_price > alert.target_price:
                triggered = True
            elif alert.condition == 'below' and current_price < alert.target_price:
                triggered = True
            elif alert.condition == 'cross_up' and current_price > alert.target_price:
                # Would need previous price to check for crossing
                triggered = True
            elif alert.condition == 'cross_down' and current_price < alert.target_price:
                # Would need previous price to check for crossing
                triggered = True
            
            if triggered:
                alert.triggered_at = datetime.now()
                alert.is_active = False
                triggered_alerts.append(alert)
                print(f"🚨 Price alert triggered: {alert.symbol} {alert.condition} {alert.target_price}")
        
        return triggered_alerts
    
    def _update_alerts_in_sheets(self) -> None:
        """Update price alerts in Google Sheets."""
        sheet_name = "Market_Data"
        
        try:
            alert_data = []
            for alert in self.price_alerts:
                status = "Triggered" if alert.triggered_at else "Active" if alert.is_active else "Inactive"
                triggered_time = alert.triggered_at.strftime('%H:%M:%S') if alert.triggered_at else ""
                
                alert_data.append([
                    alert.symbol,
                    str(alert.target_price),
                    alert.condition,
                    "",  # Current price (would be filled by price update)
                    status,
                    triggered_time
                ])
            
            if alert_data:
                self.enhanced_service._update_sheet_range(
                    f'{sheet_name}!A9:F{len(alert_data) + 8}',
                    alert_data
                )
            
        except Exception as e:
            print(f"⚠️ Alerts update error: {e}")
    
    def _get_asset_class(self, symbol: str) -> str:
        """Determine asset class from symbol."""
        # Simple heuristic - would be better to look up in database
        if symbol in ['NQ', 'ES', 'YM', 'RTY', 'CL', 'GC', 'NG']:
            return 'Futures'
        elif len(symbol) > 4 and symbol[-2:].isdigit():
            return 'Options'
        else:
            return 'Stock'
    
    def _update_loop(self, interval: int) -> None:
        """Main update loop for real-time updates."""
        while self.is_updating:
            try:
                self.update_portfolio_prices()
                time.sleep(interval)
            except Exception as e:
                print(f"⚠️ Update loop error: {e}")
                time.sleep(interval)
    
    def _ensure_sheet_exists(self, sheet_name: str) -> None:
        """Ensure a sheet exists, create if it doesn't."""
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
                
                print(f"✅ Created market data sheet: {sheet_name}")
            else:
                print(f"✅ Market data sheet exists: {sheet_name}")
                
        except Exception as e:
            print(f"⚠️ Error managing market data sheet {sheet_name}: {e}")
    
    def get_market_data_summary(self) -> Dict[str, Any]:
        """Get summary of market data integration."""
        return {
            'provider': self.provider.__class__.__name__,
            'is_updating': self.is_updating,
            'last_update': self.last_update_time.isoformat() if self.last_update_time else None,
            'active_alerts': len([a for a in self.price_alerts if a.is_active]),
            'total_alerts': len(self.price_alerts),
            'portfolio_symbols': len(self._get_portfolio_symbols())
        }

