"""Advanced performance analytics for trading journal."""

import sqlite3
import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Any
from datetime import datetime, timedelta
from .futures_tracking import FuturesPositionTracker
from .options_tracking import OptionsPositionTracker


class PerformanceAnalytics:
    """Advanced performance analytics and insights."""
    
    def __init__(self, db_path: str):
        self.db_path = db_path
        self.futures_tracker = FuturesPositionTracker(db_path)
        self.options_tracker = OptionsPositionTracker(db_path)
    
    def get_comprehensive_performance(self) -> Dict[str, Any]:
        """Get comprehensive performance metrics across all asset classes."""
        # Get futures performance
        futures_perf = self.futures_tracker.calculate_futures_performance()
        
        # Get options performance
        options_perf = self.options_tracker.calculate_options_performance()
        
        # Get basic trades performance (stocks, ETFs)
        basic_perf = self._get_basic_trades_performance()
        
        # Combine all performance metrics
        total_realized_pnl = (futures_perf.get('total_realized_pnl', 0) + 
                             options_perf.get('total_realized_pnl', 0) + 
                             basic_perf.get('total_realized_pnl', 0))
        
        total_commissions = (futures_perf.get('total_commissions', 0) + 
                           options_perf.get('total_commissions', 0) + 
                           basic_perf.get('total_commissions', 0))
        
        total_trades = (futures_perf.get('total_trades', 0) + 
                       options_perf.get('total_trades', 0) + 
                       basic_perf.get('total_trades', 0))
        
        closed_trades = (futures_perf.get('closed_trades', 0) + 
                        options_perf.get('closed_trades', 0) + 
                        basic_perf.get('closed_trades', 0))
        
        # Calculate overall win rate
        winning_trades = (futures_perf.get('win_rate', 0) * futures_perf.get('closed_trades', 0) / 100 +
                         options_perf.get('win_rate', 0) * options_perf.get('closed_trades', 0) / 100 +
                         basic_perf.get('win_rate', 0) * basic_perf.get('closed_trades', 0) / 100)
        
        overall_win_rate = (winning_trades / closed_trades * 100) if closed_trades > 0 else 0
        
        return {
            'total_realized_pnl': total_realized_pnl,
            'total_commissions': total_commissions,
            'net_pnl': total_realized_pnl - total_commissions,
            'total_trades': total_trades,
            'closed_trades': closed_trades,
            'overall_win_rate': round(overall_win_rate, 2),
            'commission_impact': round((total_commissions / total_realized_pnl * 100), 2) if total_realized_pnl > 0 else 0,
            'futures_performance': futures_perf,
            'options_performance': options_perf,
            'basic_performance': basic_perf
        }
    
    def _get_basic_trades_performance(self) -> Dict[str, Any]:
        """Get performance for basic trades (stocks, ETFs)."""
        conn = sqlite3.connect(self.db_path)
        
        # Get basic trades with realized P&L calculation
        query = '''
            SELECT 
                t.trade_date,
                a.account_name,
                i.symbol,
                i.asset_class,
                t.trade_type,
                t.quantity,
                t.price,
                t.commission,
                (t.quantity * t.price) as trade_value
            FROM trades t
            JOIN accounts a ON t.account_id = a.account_id
            JOIN instruments i ON t.instrument_id = i.instrument_id
            WHERE i.asset_class NOT IN ('Futures', 'Options')
            ORDER BY t.trade_date, t.created_at
        '''
        
        trades_df = pd.read_sql_query(query, conn)
        conn.close()
        
        if trades_df.empty:
            return {
                'total_realized_pnl': 0,
                'total_commissions': 0,
                'total_trades': 0,
                'closed_trades': 0,
                'win_rate': 0
            }
        
        total_commissions = trades_df['commission'].sum()
        total_realized_pnl = 0.0
        
        # Calculate realized P&L using FIFO
        for symbol in trades_df['symbol'].unique():
            symbol_trades = trades_df[trades_df['symbol'] == symbol].copy()
            symbol_trades = symbol_trades.sort_values('trade_date')
            
            buy_trades = []
            symbol_realized_pnl = 0.0
            
            for _, trade in symbol_trades.iterrows():
                if trade['trade_type'] == 'BUY':
                    buy_trades.append({'quantity': trade['quantity'], 'price': trade['price']})
                elif trade['trade_type'] == 'SELL':
                    sell_qty = trade['quantity']
                    sell_price = trade['price']
                    
                    while sell_qty > 0 and buy_trades:
                        buy_trade = buy_trades[0]
                        qty_to_close = min(sell_qty, buy_trade['quantity'])
                        
                        symbol_realized_pnl += qty_to_close * (sell_price - buy_trade['price'])
                        
                        sell_qty -= qty_to_close
                        buy_trade['quantity'] -= qty_to_close
                        
                        if buy_trade['quantity'] == 0:
                            buy_trades.pop(0)
            
            total_realized_pnl += symbol_realized_pnl
        
        # Calculate win rate (simplified)
        win_rate = 100.0 if total_realized_pnl > 0 else 0.0
        
        return {
            'total_realized_pnl': total_realized_pnl,
            'total_commissions': total_commissions,
            'total_trades': len(trades_df),
            'closed_trades': len(trades_df[trades_df['trade_type'] == 'SELL']),
            'win_rate': win_rate
        }
    
    def get_time_based_analysis(self) -> Dict[str, Any]:
        """Get time-based performance analysis."""
        conn = sqlite3.connect(self.db_path)
        
        # Get all trades with realized P&L
        query = '''
            SELECT 
                t.trade_date,
                t.trade_type,
                t.quantity,
                t.price,
                t.commission,
                i.symbol,
                i.asset_class,
                CASE 
                    WHEN t.trade_type = 'SELL' THEN 
                        (SELECT SUM(t2.quantity * t2.price) / SUM(t2.quantity)
                         FROM trades t2 
                         JOIN instruments i2 ON t2.instrument_id = i2.instrument_id
                         WHERE i2.symbol = i.symbol 
                         AND t2.trade_type = 'BUY' 
                         AND t2.trade_date <= t.trade_date
                         AND t2.created_at <= t.created_at)
                    ELSE NULL
                END as avg_buy_price
            FROM trades t
            JOIN accounts a ON t.account_id = a.account_id
            JOIN instruments i ON t.instrument_id = i.instrument_id
            ORDER BY t.trade_date, t.created_at
        '''
        
        trades_df = pd.read_sql_query(query, conn)
        conn.close()
        
        if trades_df.empty:
            return {}
        
        # Convert trade_date to datetime
        trades_df['trade_date'] = pd.to_datetime(trades_df['trade_date'])
        
        # Calculate daily P&L
        daily_pnl = []
        for _, trade in trades_df.iterrows():
            if trade['trade_type'] == 'SELL' and pd.notna(trade['avg_buy_price']):
                if trade['asset_class'] == 'Futures':
                    # Get point value for futures
                    point_value = 50.0 if trade['symbol'] == 'ES' else 20.0 if trade['symbol'] == 'NQ' else 1.0
                    pnl = trade['quantity'] * (trade['price'] - trade['avg_buy_price']) * point_value
                elif trade['asset_class'] == 'Options':
                    pnl = trade['quantity'] * (trade['price'] - trade['avg_buy_price']) * 100
                else:
                    pnl = trade['quantity'] * (trade['price'] - trade['avg_buy_price'])
                
                daily_pnl.append({
                    'date': trade['trade_date'].date(),
                    'symbol': trade['symbol'],
                    'pnl': pnl,
                    'commission': trade['commission']
                })
        
        if not daily_pnl:
            return {}
        
        daily_df = pd.DataFrame(daily_pnl)
        daily_df['net_pnl'] = daily_df['pnl'] - daily_df['commission']
        
        # Group by date
        daily_summary = daily_df.groupby('date').agg({
            'net_pnl': 'sum',
            'pnl': 'sum',
            'commission': 'sum'
        }).reset_index()
        
        # Calculate monthly summary
        daily_summary['month'] = pd.to_datetime(daily_summary['date']).dt.to_period('M')
        monthly_summary = daily_summary.groupby('month').agg({
            'net_pnl': 'sum',
            'pnl': 'sum',
            'commission': 'sum'
        }).reset_index()
        
        return {
            'daily_performance': daily_summary.to_dict('records'),
            'monthly_performance': monthly_summary.to_dict('records'),
            'best_day': daily_summary.loc[daily_summary['net_pnl'].idxmax()].to_dict() if not daily_summary.empty else {},
            'worst_day': daily_summary.loc[daily_summary['net_pnl'].idxmin()].to_dict() if not daily_summary.empty else {},
            'total_trading_days': len(daily_summary),
            'profitable_days': len(daily_summary[daily_summary['net_pnl'] > 0]),
            'daily_win_rate': len(daily_summary[daily_summary['net_pnl'] > 0]) / len(daily_summary) * 100 if not daily_summary.empty else 0
        }
    
    def get_symbol_analysis(self) -> Dict[str, Any]:
        """Get performance analysis by symbol."""
        conn = sqlite3.connect(self.db_path)
        
        # Get all trades with position tracking
        query = '''
            SELECT 
                i.symbol,
                i.asset_class,
                t.trade_type,
                t.quantity,
                t.price,
                t.commission,
                t.trade_date
            FROM trades t
            JOIN accounts a ON t.account_id = a.account_id
            JOIN instruments i ON t.instrument_id = i.instrument_id
            ORDER BY i.symbol, t.trade_date, t.created_at
        '''
        
        trades_df = pd.read_sql_query(query, conn)
        conn.close()
        
        if trades_df.empty:
            return {}
        
        symbol_analysis = {}
        
        for symbol in trades_df['symbol'].unique():
            symbol_trades = trades_df[trades_df['symbol'] == symbol].copy()
            symbol_trades = symbol_trades.sort_values('trade_date')
            
            # Calculate realized P&L for this symbol
            realized_pnl = 0.0
            total_commissions = symbol_trades['commission'].sum()
            total_volume = (symbol_trades['quantity'] * symbol_trades['price']).sum()
            
            if symbol_trades['asset_class'].iloc[0] == 'Futures':
                # Use futures tracking
                futures_trades = self.futures_tracker.get_futures_trade_history()
                symbol_futures = futures_trades[futures_trades['symbol'] == symbol]
                realized_pnl = symbol_futures['realized_pnl'].sum()
            elif symbol_trades['asset_class'].iloc[0] == 'Options':
                # Use options tracking
                options_trades = self.options_tracker.get_options_trade_history()
                symbol_options = options_trades[options_trades['symbol'] == symbol]
                realized_pnl = symbol_options['realized_pnl'].sum()
            else:
                # Calculate FIFO for basic trades
                buy_trades = []
                for _, trade in symbol_trades.iterrows():
                    if trade['trade_type'] == 'BUY':
                        buy_trades.append({'quantity': trade['quantity'], 'price': trade['price']})
                    elif trade['trade_type'] == 'SELL':
                        sell_qty = trade['quantity']
                        sell_price = trade['price']
                        
                        while sell_qty > 0 and buy_trades:
                            buy_trade = buy_trades[0]
                            qty_to_close = min(sell_qty, buy_trade['quantity'])
                            
                            realized_pnl += qty_to_close * (sell_price - buy_trade['price'])
                            
                            sell_qty -= qty_to_close
                            buy_trade['quantity'] -= qty_to_close
                            
                            if buy_trade['quantity'] == 0:
                                buy_trades.pop(0)
            
            symbol_analysis[symbol] = {
                'symbol': symbol,
                'asset_class': symbol_trades['asset_class'].iloc[0],
                'total_trades': len(symbol_trades),
                'total_volume': total_volume,
                'realized_pnl': realized_pnl,
                'commissions': total_commissions,
                'net_pnl': realized_pnl - total_commissions,
                'avg_trade_size': total_volume / len(symbol_trades) if len(symbol_trades) > 0 else 0,
                'win_rate': 100.0 if realized_pnl > 0 else 0.0
            }
        
        # Sort by realized P&L
        sorted_symbols = sorted(symbol_analysis.values(), key=lambda x: x['realized_pnl'], reverse=True)
        
        return {
            'symbol_performance': sorted_symbols,
            'best_performer': sorted_symbols[0] if sorted_symbols else {},
            'worst_performer': sorted_symbols[-1] if sorted_symbols else {},
            'total_symbols': len(sorted_symbols)
        }
    
    def get_risk_analysis(self) -> Dict[str, Any]:
        """Get risk analysis and drawdown metrics."""
        # Get time-based analysis for drawdown calculation
        time_analysis = self.get_time_based_analysis()
        
        if not time_analysis or not time_analysis.get('daily_performance'):
            return {}
        
        daily_pnl = pd.DataFrame(time_analysis['daily_performance'])
        daily_pnl['cumulative_pnl'] = daily_pnl['net_pnl'].cumsum()
        
        # Calculate maximum drawdown
        running_max = daily_pnl['cumulative_pnl'].expanding().max()
        drawdown = daily_pnl['cumulative_pnl'] - running_max
        max_drawdown = drawdown.min()
        
        # Calculate volatility (standard deviation of daily returns)
        daily_returns = daily_pnl['net_pnl'].pct_change().dropna()
        volatility = daily_returns.std() * np.sqrt(252) if len(daily_returns) > 1 else 0  # Annualized
        
        # Calculate Sharpe ratio (simplified)
        avg_daily_return = daily_pnl['net_pnl'].mean()
        sharpe_ratio = (avg_daily_return / daily_returns.std()) * np.sqrt(252) if daily_returns.std() > 0 else 0
        
        return {
            'max_drawdown': max_drawdown,
            'max_drawdown_pct': (max_drawdown / running_max.max() * 100) if running_max.max() > 0 else 0,
            'volatility': volatility,
            'sharpe_ratio': sharpe_ratio,
            'avg_daily_return': avg_daily_return,
            'best_day': daily_pnl['net_pnl'].max(),
            'worst_day': daily_pnl['net_pnl'].min(),
            'consecutive_winning_days': self._calculate_consecutive_days(daily_pnl['net_pnl'], True),
            'consecutive_losing_days': self._calculate_consecutive_days(daily_pnl['net_pnl'], False)
        }
    
    def _calculate_consecutive_days(self, daily_pnl: pd.Series, winning: bool) -> int:
        """Calculate maximum consecutive winning or losing days."""
        if winning:
            condition = daily_pnl > 0
        else:
            condition = daily_pnl < 0
        
        max_consecutive = 0
        current_consecutive = 0
        
        for value in condition:
            if value:
                current_consecutive += 1
                max_consecutive = max(max_consecutive, current_consecutive)
            else:
                current_consecutive = 0
        
        return max_consecutive


