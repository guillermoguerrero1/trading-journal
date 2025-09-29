"""Enhanced dashboard with comprehensive trading metrics and analytics."""

import sqlite3
import pandas as pd
from typing import Any, Dict, List, Tuple
from datetime import datetime, timedelta
from config.defaults import DEFAULT_SHEETS_CONFIG


class EnhancedDashboard:
    """Enhanced dashboard with comprehensive trading analytics."""
    
    def __init__(self, db_path: str):
        self.db_path = db_path
    
    def get_trade_statistics(self) -> Dict[str, Any]:
        """Calculate comprehensive trade statistics."""
        conn = sqlite3.connect(self.db_path)
        
        # Basic trade counts
        query = '''
            SELECT 
                COUNT(*) as total_trades,
                COUNT(CASE WHEN trade_type = 'BUY' THEN 1 END) as buy_trades,
                COUNT(CASE WHEN trade_type = 'SELL' THEN 1 END) as sell_trades,
                COUNT(DISTINCT symbol) as unique_symbols,
                COUNT(DISTINCT account_name) as unique_accounts,
                MIN(trade_date) as first_trade_date,
                MAX(trade_date) as last_trade_date
            FROM trades t
            JOIN accounts a ON t.account_id = a.account_id
            JOIN instruments i ON t.instrument_id = i.instrument_id
        '''
        
        stats = pd.read_sql_query(query, conn).iloc[0].to_dict()
        
        # Volume and value statistics
        volume_query = '''
            SELECT 
                SUM(quantity * price) as total_volume,
                SUM(commission) as total_commissions,
                AVG(quantity * price) as avg_trade_size,
                MAX(quantity * price) as largest_trade,
                MIN(quantity * price) as smallest_trade
            FROM trades t
            JOIN instruments i ON t.instrument_id = i.instrument_id
        '''
        
        volume_stats = pd.read_sql_query(volume_query, conn).iloc[0].to_dict()
        stats.update(volume_stats)
        
        # Calculate trading days
        if stats['first_trade_date'] and stats['last_trade_date']:
            first_date = datetime.strptime(stats['first_trade_date'], '%Y-%m-%d')
            last_date = datetime.strptime(stats['last_trade_date'], '%Y-%m-%d')
            stats['trading_days'] = (last_date - first_date).days + 1
            stats['trades_per_day'] = stats['total_trades'] / stats['trading_days'] if stats['trading_days'] > 0 else 0
        else:
            stats['trading_days'] = 0
            stats['trades_per_day'] = 0
        
        conn.close()
        return stats
    
    def get_performance_metrics(self) -> Dict[str, Any]:
        """Calculate performance metrics with corrected P&L calculations."""
        from .dashboard_fixes import DashboardCalculator
        
        calculator = DashboardCalculator(self.db_path)
        return calculator.get_corrected_performance_metrics()
    
    def get_top_traded_symbols(self, limit: int = 10) -> pd.DataFrame:
        """Get top traded symbols by volume and frequency."""
        conn = sqlite3.connect(self.db_path)
        
        query = '''
            SELECT 
                i.symbol,
                i.asset_class,
                COUNT(*) as trade_count,
                SUM(t.quantity) as total_quantity,
                SUM(t.quantity * t.price) as total_volume,
                AVG(t.price) as avg_price,
                MIN(t.trade_date) as first_trade,
                MAX(t.trade_date) as last_trade
            FROM trades t
            JOIN instruments i ON t.instrument_id = i.instrument_id
            GROUP BY i.symbol, i.asset_class
            ORDER BY total_volume DESC
            LIMIT ?
        '''
        
        df = pd.read_sql_query(query, conn, params=(limit,))
        conn.close()
        
        return df
    
    def get_asset_class_breakdown(self) -> pd.DataFrame:
        """Get breakdown by asset class."""
        conn = sqlite3.connect(self.db_path)
        
        query = '''
            SELECT 
                COALESCE(i.asset_class, 'Unknown') as asset_class,
                COUNT(*) as trade_count,
                COUNT(DISTINCT i.symbol) as unique_symbols,
                SUM(t.quantity * t.price) as total_volume,
                SUM(t.commission) as total_commissions,
                AVG(t.quantity * t.price) as avg_trade_size
            FROM trades t
            JOIN instruments i ON t.instrument_id = i.instrument_id
            GROUP BY i.asset_class
            ORDER BY total_volume DESC
        '''
        
        df = pd.read_sql_query(query, conn)
        conn.close()
        
        return df
    
    def get_monthly_performance(self) -> pd.DataFrame:
        """Get monthly performance breakdown."""
        conn = sqlite3.connect(self.db_path)
        
        query = '''
            SELECT 
                strftime('%Y-%m', t.trade_date) as month,
                COUNT(*) as trade_count,
                SUM(t.quantity * t.price) as total_volume,
                SUM(t.commission) as total_commissions,
                COUNT(DISTINCT i.symbol) as unique_symbols
            FROM trades t
            JOIN instruments i ON t.instrument_id = i.instrument_id
            GROUP BY strftime('%Y-%m', t.trade_date)
            ORDER BY month DESC
        '''
        
        df = pd.read_sql_query(query, conn)
        conn.close()
        
        return df
    
    def get_current_positions_summary(self) -> pd.DataFrame:
        """Get current positions with corrected P&L and return calculations."""
        from .dashboard_fixes import DashboardCalculator
        
        calculator = DashboardCalculator(self.db_path)
        return calculator.get_current_positions_with_correct_calculations()
    
    def _calculate_realized_pnl(self, trades_df: pd.DataFrame) -> Dict[str, float]:
        """Calculate realized P&L using proper position tracking for futures/options and FIFO for others."""
        from .futures_tracking import FuturesPositionTracker
        from .options_tracking import OptionsPositionTracker
        
        total_pnl = 0.0
        pnl_by_symbol = {}
        
        # Separate trades by asset class
        futures_trades = trades_df[trades_df['asset_class'] == 'Futures'] if 'asset_class' in trades_df.columns else pd.DataFrame()
        options_trades = trades_df[trades_df['asset_class'] == 'Options'] if 'asset_class' in trades_df.columns else pd.DataFrame()
        basic_trades = trades_df[~trades_df['asset_class'].isin(['Futures', 'Options'])] if 'asset_class' in trades_df.columns else trades_df
        
        # Calculate futures P&L using proper position tracking
        if not futures_trades.empty:
            futures_tracker = FuturesPositionTracker(self.db_path)
            futures_performance = futures_tracker.calculate_futures_performance()
            total_pnl += futures_performance.get('total_realized_pnl', 0)
            
            # Get individual symbol P&L from futures tracking
            futures_positions = futures_tracker.get_futures_positions_summary()
            for _, pos in futures_positions.iterrows():
                pnl_by_symbol[pos['symbol']] = pos['total_realized_pnl']
        
        # Calculate options P&L using proper position tracking
        if not options_trades.empty:
            options_tracker = OptionsPositionTracker(self.db_path)
            options_performance = options_tracker.calculate_options_performance()
            total_pnl += options_performance.get('total_realized_pnl', 0)
            
            # Get individual symbol P&L from options tracking
            options_positions = options_tracker.get_options_positions_summary()
            for _, pos in options_positions.iterrows():
                pnl_by_symbol[pos['symbol']] = pos['total_realized_pnl']
        
        # Calculate basic trades P&L using FIFO method
        if not basic_trades.empty:
            for symbol in basic_trades['symbol'].unique():
                symbol_trades = basic_trades[basic_trades['symbol'] == symbol].copy()
                symbol_trades = symbol_trades.sort_values('trade_date')
                
                buy_trades = symbol_trades[symbol_trades['trade_type'] == 'BUY'].copy()
                sell_trades = symbol_trades[symbol_trades['trade_type'] == 'SELL'].copy()
                
                symbol_pnl = 0.0
                
                # Get asset class for this symbol
                asset_class = symbol_trades['asset_class'].iloc[0] if 'asset_class' in symbol_trades.columns else 'Stock'
                
                for _, sell_trade in sell_trades.iterrows():
                    remaining_sell_qty = sell_trade['quantity']
                    
                    for idx, buy_trade in buy_trades.iterrows():
                        if remaining_sell_qty <= 0:
                            break
                        
                        available_buy_qty = buy_trade['quantity']
                        qty_to_close = min(remaining_sell_qty, available_buy_qty)
                        
                        # Calculate P&L based on asset class
                        price_diff = sell_trade['price'] - buy_trade['price']
                        
                        if asset_class == 'Stock' or asset_class == 'ETF':
                            # Stock/ETF: P&L = quantity * price_difference
                            pnl = qty_to_close * price_diff
                        else:
                            # Default to stock calculation
                            pnl = qty_to_close * price_diff
                        
                        symbol_pnl += pnl
                        
                        # Update quantities
                        remaining_sell_qty -= qty_to_close
                        buy_trades.loc[idx, 'quantity'] -= qty_to_close
                
                pnl_by_symbol[symbol] = symbol_pnl
                total_pnl += symbol_pnl
        
        return {
            'total_pnl': total_pnl,
            'by_symbol': pnl_by_symbol
        }
    
    def _calculate_win_loss_stats(self, trades_df: pd.DataFrame) -> Dict[str, float]:
        """Calculate win/loss statistics."""
        # This is a simplified version - in practice, you'd need to track individual trade outcomes
        # For now, we'll use position-based calculations
        
        realized_pnl = self._calculate_realized_pnl(trades_df)
        pnl_values = list(realized_pnl['by_symbol'].values())
        
        if not pnl_values:
            return {
                'win_rate': 0,
                'avg_win': 0,
                'avg_loss': 0,
                'profit_factor': 0,
                'largest_win': 0,
                'largest_loss': 0
            }
        
        wins = [pnl for pnl in pnl_values if pnl > 0]
        losses = [pnl for pnl in pnl_values if pnl < 0]
        
        win_rate = len(wins) / len(pnl_values) * 100 if pnl_values else 0
        avg_win = sum(wins) / len(wins) if wins else 0
        avg_loss = sum(losses) / len(losses) if losses else 0
        profit_factor = abs(sum(wins) / sum(losses)) if losses and sum(losses) != 0 else 0
        
        return {
            'win_rate': round(win_rate, 2),
            'avg_win': round(avg_win, 2),
            'avg_loss': round(avg_loss, 2),
            'profit_factor': round(profit_factor, 2),
            'largest_win': round(max(wins), 2) if wins else 0,
            'largest_loss': round(min(losses), 2) if losses else 0
        }
    
    def generate_enhanced_dashboard_data(self) -> Dict[str, Any]:
        """Generate comprehensive dashboard data."""
        return {
            'trade_statistics': self.get_trade_statistics(),
            'performance_metrics': self.get_performance_metrics(),
            'top_symbols': self.get_top_traded_symbols(10),
            'asset_breakdown': self.get_asset_class_breakdown(),
            'monthly_performance': self.get_monthly_performance(),
            'current_positions': self.get_current_positions_summary(),
            'last_updated': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }


def update_enhanced_dashboard(service: Any, spreadsheet_id: str, db_path: str) -> None:
    """Update Google Sheets with enhanced dashboard data."""
    dashboard = EnhancedDashboard(db_path)
    data = dashboard.generate_enhanced_dashboard_data()
    
    # Prepare data for Google Sheets
    all_data = []
    
    # Header
    all_data.append(['ENHANCED TRADING DASHBOARD'])
    all_data.append(['Last Updated:', data['last_updated']])
    all_data.append([])
    
    # Trade Statistics
    stats = data['trade_statistics']
    all_data.append(['TRADE STATISTICS'])
    all_data.append(['Total Trades:', stats.get('total_trades', 0)])
    all_data.append(['Buy Trades:', stats.get('buy_trades', 0)])
    all_data.append(['Sell Trades:', stats.get('sell_trades', 0)])
    all_data.append(['Unique Symbols:', stats.get('unique_symbols', 0)])
    all_data.append(['Trading Days:', stats.get('trading_days', 0)])
    all_data.append(['Trades per Day:', f"{stats.get('trades_per_day', 0):.2f}"])
    all_data.append(['Total Volume:', f"${stats.get('total_volume', 0):,.2f}"])
    all_data.append(['Total Commissions:', f"${stats.get('total_commissions', 0):,.2f}"])
    all_data.append(['Average Trade Size:', f"${stats.get('avg_trade_size', 0):,.2f}"])
    all_data.append([])
    
    # Performance Metrics
    perf = data['performance_metrics']
    all_data.append(['PERFORMANCE METRICS'])
    all_data.append(['Total Realized P&L:', f"${perf.get('total_realized_pnl', 0):,.2f}"])
    all_data.append(['Net P&L (after commissions):', f"${perf.get('net_pnl', 0):,.2f}"])
    all_data.append(['Win Rate:', f"{perf.get('win_rate', 0):.1f}%"])
    all_data.append(['Average Win:', f"${perf.get('avg_win', 0):,.2f}"])
    all_data.append(['Average Loss:', f"${perf.get('avg_loss', 0):,.2f}"])
    all_data.append(['Profit Factor:', f"{perf.get('profit_factor', 0):.2f}"])
    all_data.append(['Largest Win:', f"${perf.get('largest_win', 0):,.2f}"])
    all_data.append(['Largest Loss:', f"${perf.get('largest_loss', 0):,.2f}"])
    all_data.append([])
    
    # Top Traded Symbols
    all_data.append(['TOP TRADED SYMBOLS'])
    top_symbols = data['top_symbols']
    if not top_symbols.empty:
        all_data.append(['Symbol', 'Asset Class', 'Trades', 'Volume', 'Avg Price'])
        for _, row in top_symbols.iterrows():
            all_data.append([
                row['symbol'],
                row['asset_class'],
                row['trade_count'],
                f"${row['total_volume']:,.2f}",
                f"${row['avg_price']:,.2f}"
            ])
    all_data.append([])
    
    # Asset Class Breakdown
    all_data.append(['ASSET CLASS BREAKDOWN'])
    asset_breakdown = data['asset_breakdown']
    if not asset_breakdown.empty:
        all_data.append(['Asset Class', 'Trades', 'Symbols', 'Volume', 'Commissions'])
        for _, row in asset_breakdown.iterrows():
            all_data.append([
                row['asset_class'],
                row['trade_count'],
                row['unique_symbols'],
                f"${row['total_volume']:,.2f}",
                f"${row['total_commissions']:,.2f}"
            ])
    all_data.append([])
    
    # Current Positions
    all_data.append(['CURRENT POSITIONS'])
    positions = data['current_positions']
    if not positions.empty:
        all_data.append(['Symbol', 'Asset Class', 'Position Type', 'Size', 'Avg Price', 'Market Value', 'P&L', 'Return %'])
        for _, row in positions.iterrows():
            # Handle different column names for futures vs non-futures
            symbol = row['symbol']
            asset_class = row.get('asset_class', 'Unknown')
            position_type = row.get('position_type', 'LONG')
            size = row.get('position_size', row.get('net_quantity', 0))
            avg_price = row.get('avg_entry_price', row.get('avg_buy_price', 0))
            market_value = row.get('market_value', 0)
            unrealized_pnl = row.get('unrealized_pnl', 0)
            return_pct = row.get('return_pct', 0)
            
            all_data.append([
                symbol,
                asset_class,
                position_type,
                size,
                f"${avg_price:,.2f}",
                f"${market_value:,.2f}",
                f"${unrealized_pnl:,.2f}",
                f"{return_pct:.1f}%"
            ])
    
    # Update Google Sheets
    service.spreadsheets().values().update(
        spreadsheetId=spreadsheet_id,
        range=DEFAULT_SHEETS_CONFIG['enhanced_dashboard_range'],
        valueInputOption='RAW',
        body={'values': all_data}
    ).execute()
