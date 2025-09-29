"""Dashboard calculation fixes and improvements."""

import sqlite3
import pandas as pd
from typing import Dict, Any
from datetime import datetime


class DashboardCalculator:
    """Fixed dashboard calculations with proper P&L and return calculations."""
    
    def __init__(self, db_path: str):
        self.db_path = db_path
    
    def get_current_positions_with_correct_calculations(self) -> pd.DataFrame:
        """Get current positions with corrected P&L and return calculations."""
        from .futures_tracking import FuturesPositionTracker
        from .options_tracking import OptionsPositionTracker
        
        conn = sqlite3.connect(self.db_path)
        
        # Get basic positions (stocks, ETFs) with proper calculations
        query = '''
            SELECT 
                a.account_name,
                i.symbol,
                COALESCE(i.asset_class, 'Unknown') as asset_class,
                i.contract_size,
                i.tick_size,
                i.tick_value,
                i.point_value,
                SUM(CASE WHEN t.trade_type = 'BUY' THEN t.quantity ELSE -t.quantity END) as net_quantity,
                AVG(CASE WHEN t.trade_type = 'BUY' THEN t.price END) as avg_buy_price,
                SUM(CASE WHEN t.trade_type = 'BUY' THEN t.quantity * t.price ELSE 0 END) as total_cost,
                SUM(t.commission) as total_commissions,
                MAX(t.trade_date) as last_trade_date,
                COUNT(*) as trade_count,
                (SELECT price FROM trades t2 WHERE t2.instrument_id = i.instrument_id ORDER BY t2.trade_date DESC, t2.created_at DESC LIMIT 1) as current_price
            FROM trades t
            JOIN accounts a ON t.account_id = a.account_id
            JOIN instruments i ON t.instrument_id = i.instrument_id
            WHERE i.asset_class NOT IN ('Futures', 'Options')
            GROUP BY a.account_id, i.instrument_id
            HAVING net_quantity > 0
            ORDER BY total_cost DESC
        '''
        
        basic_positions_df = pd.read_sql_query(query, conn)
        conn.close()
        
        # Get futures positions using proper position tracking
        futures_tracker = FuturesPositionTracker(self.db_path)
        futures_positions = futures_tracker.get_futures_positions_summary()
        
        # Get options positions using proper position tracking
        options_tracker = OptionsPositionTracker(self.db_path)
        options_positions = options_tracker.get_options_positions_summary()
        
        # Process basic positions (stocks, ETFs) with correct calculations
        if not basic_positions_df.empty:
            # Ensure numeric types
            numeric_cols = ['net_quantity', 'avg_buy_price', 'current_price', 'contract_size', 'tick_size', 'tick_value', 'point_value']
            for col in numeric_cols:
                if col in basic_positions_df.columns:
                    basic_positions_df[col] = pd.to_numeric(basic_positions_df[col], errors='coerce').fillna(0)
            
            # Calculate additional metrics
            basic_positions_df['position_type'] = 'LONG'  # Basic positions are always long
            basic_positions_df['market_value'] = 0.0
            basic_positions_df['unrealized_pnl'] = 0.0
            basic_positions_df['total_realized_pnl'] = 0.0
            
            # Stock calculations
            stock_mask = basic_positions_df['asset_class'] == 'Stock'
            basic_positions_df.loc[stock_mask, 'market_value'] = basic_positions_df.loc[stock_mask, 'net_quantity'] * basic_positions_df.loc[stock_mask, 'current_price']
            basic_positions_df.loc[stock_mask, 'unrealized_pnl'] = (basic_positions_df.loc[stock_mask, 'current_price'] - basic_positions_df.loc[stock_mask, 'avg_buy_price']) * basic_positions_df.loc[stock_mask, 'net_quantity']
            
            # ETF calculations (similar to stocks)
            etf_mask = basic_positions_df['asset_class'] == 'ETF'
            basic_positions_df.loc[etf_mask, 'market_value'] = basic_positions_df.loc[etf_mask, 'net_quantity'] * basic_positions_df.loc[etf_mask, 'current_price']
            basic_positions_df.loc[etf_mask, 'unrealized_pnl'] = (basic_positions_df.loc[etf_mask, 'current_price'] - basic_positions_df.loc[etf_mask, 'avg_buy_price']) * basic_positions_df.loc[etf_mask, 'net_quantity']
            
            # Calculate total invested and return percentage
            basic_positions_df['total_invested'] = basic_positions_df['total_cost'] + basic_positions_df['total_commissions']
            basic_positions_df['return_pct'] = (basic_positions_df['unrealized_pnl'] / basic_positions_df['total_invested'] * 100).round(2)
            
            # Rename columns to match futures/options format
            basic_positions_df = basic_positions_df.rename(columns={
                'net_quantity': 'position_size',
                'avg_buy_price': 'avg_entry_price',
                'last_trade_date': 'last_trade_date'
            })
        else:
            basic_positions_df = pd.DataFrame()
        
        # Process futures positions with correct calculations
        if not futures_positions.empty:
            # Add missing columns for consistency
            futures_positions['total_cost'] = 0.0  # Not applicable for futures
            futures_positions['total_commissions'] = 0.0  # Will be calculated separately
            futures_positions['trade_count'] = 0  # Will be calculated separately
            futures_positions['total_invested'] = 0.0  # Not applicable for futures
            futures_positions['return_pct'] = 0.0  # Will be calculated
            
            # Calculate return percentage for futures (based on notional value)
            notional_value = futures_positions['position_size'] * futures_positions['avg_entry_price'] * futures_positions['point_value']
            futures_positions['return_pct'] = (futures_positions['unrealized_pnl'] / notional_value * 100).round(2)
            
            # Ensure asset_class is properly set
            futures_positions['asset_class'] = 'Futures'
        
        # Process options positions with correct calculations
        if not options_positions.empty:
            # Add missing columns for consistency
            options_positions['total_cost'] = 0.0  # Not applicable for options
            options_positions['total_commissions'] = 0.0  # Will be calculated separately
            options_positions['trade_count'] = 0  # Will be calculated separately
            options_positions['total_invested'] = 0.0  # Not applicable for options
            options_positions['return_pct'] = 0.0  # Will be calculated
            
            # Calculate return percentage for options (based on premium paid)
            premium_paid = options_positions['position_size'] * options_positions['avg_entry_price'] * 100
            options_positions['return_pct'] = (options_positions['unrealized_pnl'] / premium_paid * 100).round(2)
            
            # Use option_description as symbol for display
            options_positions['symbol'] = options_positions['option_description']
            options_positions['asset_class'] = 'Options'
        
        # Combine all dataframes
        all_dataframes = []
        if not basic_positions_df.empty:
            all_dataframes.append(basic_positions_df)
        if not futures_positions.empty:
            all_dataframes.append(futures_positions)
        if not options_positions.empty:
            all_dataframes.append(options_positions)
        
        if all_dataframes:
            # Ensure all have the same columns
            all_columns = set()
            for df in all_dataframes:
                all_columns.update(df.columns)
            
            for df in all_dataframes:
                for col in all_columns:
                    if col not in df.columns:
                        if col in ['asset_class', 'position_type']:
                            df[col] = 'Unknown'
                        else:
                            df[col] = 0.0
            
            df = pd.concat(all_dataframes, ignore_index=True)
        else:
            df = pd.DataFrame()
        
        return df
    
    def get_corrected_performance_metrics(self) -> Dict[str, Any]:
        """Get corrected performance metrics with proper P&L calculations."""
        from .futures_tracking import FuturesPositionTracker
        from .options_tracking import OptionsPositionTracker
        
        conn = sqlite3.connect(self.db_path)
        
        # Get all trades
        trades_query = '''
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
            ORDER BY t.trade_date, t.created_at
        '''
        
        trades_df = pd.read_sql_query(trades_query, conn)
        conn.close()
        
        if trades_df.empty:
            return {}
        
        # Calculate realized P&L using proper position tracking
        total_realized_pnl = 0.0
        total_commissions = trades_df['commission'].sum()
        
        # Get futures P&L
        futures_tracker = FuturesPositionTracker(self.db_path)
        futures_performance = futures_tracker.calculate_futures_performance()
        total_realized_pnl += futures_performance.get('total_realized_pnl', 0)
        
        # Get options P&L
        options_tracker = OptionsPositionTracker(self.db_path)
        options_performance = options_tracker.calculate_options_performance()
        total_realized_pnl += options_performance.get('total_realized_pnl', 0)
        
        # Get basic trades P&L (stocks, ETFs)
        basic_trades = trades_df[~trades_df['asset_class'].isin(['Futures', 'Options'])]
        basic_pnl = self._calculate_basic_trades_pnl(basic_trades)
        total_realized_pnl += basic_pnl
        
        # Calculate win/loss statistics
        win_loss_stats = self._calculate_win_loss_stats_from_positions()
        
        return {
            'total_realized_pnl': total_realized_pnl,
            'total_commissions': total_commissions,
            'net_pnl': total_realized_pnl - total_commissions,
            'win_rate': win_loss_stats['win_rate'],
            'avg_win': win_loss_stats['avg_win'],
            'avg_loss': win_loss_stats['avg_loss'],
            'profit_factor': win_loss_stats['profit_factor'],
            'largest_win': win_loss_stats['largest_win'],
            'largest_loss': win_loss_stats['largest_loss']
        }
    
    def _calculate_basic_trades_pnl(self, trades_df: pd.DataFrame) -> float:
        """Calculate P&L for basic trades (stocks, ETFs) using FIFO method."""
        if trades_df.empty:
            return 0.0
        
        total_pnl = 0.0
        
        for symbol in trades_df['symbol'].unique():
            symbol_trades = trades_df[trades_df['symbol'] == symbol].copy()
            symbol_trades = symbol_trades.sort_values('trade_date')
            
            buy_trades = symbol_trades[symbol_trades['trade_type'] == 'BUY'].copy()
            sell_trades = symbol_trades[symbol_trades['trade_type'] == 'SELL'].copy()
            
            symbol_pnl = 0.0
            
            for _, sell_trade in sell_trades.iterrows():
                remaining_sell_qty = sell_trade['quantity']
                
                for idx, buy_trade in buy_trades.iterrows():
                    if remaining_sell_qty <= 0:
                        break
                    
                    available_buy_qty = buy_trade['quantity']
                    qty_to_close = min(remaining_sell_qty, available_buy_qty)
                    
                    # Calculate P&L
                    price_diff = sell_trade['price'] - buy_trade['price']
                    pnl = qty_to_close * price_diff
                    symbol_pnl += pnl
                    
                    # Update quantities
                    remaining_sell_qty -= qty_to_close
                    buy_trades.loc[idx, 'quantity'] -= qty_to_close
            
            total_pnl += symbol_pnl
        
        return total_pnl
    
    def _calculate_win_loss_stats_from_positions(self) -> Dict[str, float]:
        """Calculate win/loss statistics from position data."""
        from .futures_tracking import FuturesPositionTracker
        from .options_tracking import OptionsPositionTracker
        
        # Get all realized P&L values
        pnl_values = []
        
        # Futures P&L
        futures_tracker = FuturesPositionTracker(self.db_path)
        futures_performance = futures_tracker.calculate_futures_performance()
        if futures_performance.get('total_realized_pnl', 0) != 0:
            pnl_values.append(futures_performance['total_realized_pnl'])
        
        # Options P&L
        options_tracker = OptionsPositionTracker(self.db_path)
        options_performance = options_tracker.calculate_options_performance()
        if options_performance.get('total_realized_pnl', 0) != 0:
            pnl_values.append(options_performance['total_realized_pnl'])
        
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
