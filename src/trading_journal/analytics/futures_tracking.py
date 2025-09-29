"""Futures position tracking and P&L calculations."""

import sqlite3
import pandas as pd
from typing import Dict, List, Tuple, Any
from datetime import datetime


class FuturesPositionTracker:
    """Tracks futures positions and calculates P&L based on opening/closing trades."""
    
    def __init__(self, db_path: str):
        self.db_path = db_path
    
    def get_futures_trades(self) -> pd.DataFrame:
        """Get all futures trades with proper position tracking."""
        conn = sqlite3.connect(self.db_path)
        
        query = '''
            SELECT 
                t.trade_id,
                t.trade_date,
                a.account_name,
                i.symbol,
                i.asset_class,
                i.contract_size,
                i.tick_size,
                i.tick_value,
                i.point_value,
                t.trade_type,
                t.quantity,
                t.price,
                t.commission,
                t.notes
            FROM trades t
            JOIN accounts a ON t.account_id = a.account_id
            JOIN instruments i ON t.instrument_id = i.instrument_id
            WHERE i.asset_class = 'Futures'
            ORDER BY t.trade_date, t.created_at
        '''
        
        df = pd.read_sql_query(query, conn)
        conn.close()
        
        if df.empty:
            return df
        
        # Add position tracking columns
        df['position_type'] = None  # 'LONG' or 'SHORT'
        df['position_size'] = 0.0   # Net position size
        df['avg_entry_price'] = 0.0 # Average entry price for current position
        df['realized_pnl'] = 0.0    # P&L from closed positions
        df['unrealized_pnl'] = 0.0  # P&L from open positions
        
        return df
    
    def calculate_position_tracking(self, trades_df: pd.DataFrame) -> pd.DataFrame:
        """Calculate position tracking for futures trades."""
        if trades_df.empty:
            return trades_df
        
        # Initialize tracking columns
        trades_df['position_type'] = None
        trades_df['position_size'] = 0.0
        trades_df['avg_entry_price'] = 0.0
        trades_df['realized_pnl'] = 0.0
        trades_df['unrealized_pnl'] = 0.0
        
        # Group by symbol and account for position tracking
        for (symbol, account), group in trades_df.groupby(['symbol', 'account_name']):
            # Keep original index for proper updating
            group = group.sort_values('trade_date')
            original_indices = group.index.tolist()
            
            position_size = 0.0
            avg_entry_price = 0.0
            total_cost = 0.0
            realized_pnl = 0.0
            
            for i, (idx, trade) in enumerate(group.iterrows()):
                quantity = trade['quantity']
                price = trade['price']
                trade_type = trade['trade_type']
                point_value = trade.get('point_value', 1.0)
                
                if trade_type == 'BUY':
                    # Opening or adding to long position
                    if position_size >= 0:
                        # Adding to long position or opening new long
                        total_cost += quantity * price
                        position_size += quantity
                        avg_entry_price = total_cost / position_size if position_size > 0 else 0
                        trades_df.loc[idx, 'position_type'] = 'LONG'
                    else:
                        # Closing short position
                        close_qty = min(quantity, abs(position_size))
                        remaining_qty = quantity - close_qty
                        
                        # Calculate P&L for closed short position
                        pnl = close_qty * (avg_entry_price - price) * point_value
                        realized_pnl += pnl
                        trades_df.loc[idx, 'realized_pnl'] = pnl
                        
                        # Update position
                        position_size += close_qty
                        
                        if remaining_qty > 0:
                            # Remaining quantity opens new long position
                            total_cost = remaining_qty * price  # Start fresh
                            position_size = remaining_qty
                            avg_entry_price = price
                            trades_df.loc[idx, 'position_type'] = 'LONG'
                        else:
                            trades_df.loc[idx, 'position_type'] = 'CLOSE_SHORT'
                            # Reset for next trade
                            total_cost = 0
                            avg_entry_price = 0
                
                elif trade_type == 'SELL':
                    # Opening or adding to short position
                    if position_size <= 0:
                        # Adding to short position or opening new short
                        total_cost += quantity * price
                        position_size -= quantity
                        avg_entry_price = total_cost / abs(position_size) if position_size < 0 else 0
                        trades_df.loc[idx, 'position_type'] = 'SHORT'
                    else:
                        # Closing long position
                        close_qty = min(quantity, position_size)
                        remaining_qty = quantity - close_qty
                        
                        # Calculate P&L for closed long position
                        pnl = close_qty * (price - avg_entry_price) * point_value
                        realized_pnl += pnl
                        trades_df.loc[idx, 'realized_pnl'] = pnl
                        
                        # Update position
                        position_size -= close_qty
                        
                        if remaining_qty > 0:
                            # Remaining quantity opens new short position
                            total_cost = remaining_qty * price  # Start fresh
                            position_size = -remaining_qty
                            avg_entry_price = price
                            trades_df.loc[idx, 'position_type'] = 'SHORT'
                        else:
                            trades_df.loc[idx, 'position_type'] = 'CLOSE_LONG'
                            # Reset for next trade
                            total_cost = 0
                            avg_entry_price = 0
                
                # Update position tracking columns
                trades_df.loc[idx, 'position_size'] = position_size
                trades_df.loc[idx, 'avg_entry_price'] = avg_entry_price
                trades_df.loc[idx, 'realized_pnl'] = realized_pnl
                
                # Calculate unrealized P&L for open positions
                if position_size != 0:
                    current_price = price  # Using last trade price as current price
                    if position_size > 0:  # Long position
                        unrealized_pnl = position_size * (current_price - avg_entry_price) * point_value
                    else:  # Short position
                        unrealized_pnl = abs(position_size) * (avg_entry_price - current_price) * point_value
                    
                    trades_df.loc[idx, 'unrealized_pnl'] = unrealized_pnl
        
        return trades_df
    
    def get_futures_positions_summary(self) -> pd.DataFrame:
        """Get current futures positions with proper P&L calculations."""
        trades_df = self.get_futures_trades()
        if trades_df.empty:
            return pd.DataFrame()
        
        # Calculate position tracking
        trades_df = self.calculate_position_tracking(trades_df)
        
        # Group by symbol and account to get final positions
        positions_summary = []
        
        for (symbol, account), group in trades_df.groupby(['symbol', 'account_name']):
            # Get the final position data (last row in the group)
            final_trade = group.iloc[-1]
            position_size = final_trade['position_size']
            
            # Skip if position is closed (position_size = 0)
            if position_size == 0:
                continue
            
            avg_entry_price = final_trade['avg_entry_price']
            
            # Get the most recent price for this instrument (including market data updates)
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('''
                SELECT t.price FROM trades t
                JOIN instruments i ON t.instrument_id = i.instrument_id
                WHERE i.symbol = ? 
                ORDER BY t.trade_date DESC, t.created_at DESC 
                LIMIT 1
            ''', (symbol,))
            result = cursor.fetchone()
            current_price = result[0] if result else final_trade['price']
            conn.close()
            point_value = final_trade.get('point_value', 1.0)
            tick_size = final_trade.get('tick_size', 0.25)
            tick_value = final_trade.get('tick_value', 5.0)
            
            # Calculate P&L
            if position_size > 0:  # Long position
                unrealized_pnl = position_size * (current_price - avg_entry_price) * point_value
                position_type = 'LONG'
            else:  # Short position
                unrealized_pnl = abs(position_size) * (avg_entry_price - current_price) * point_value
                position_type = 'SHORT'
            
            # Calculate tick-based P&L
            price_diff = current_price - avg_entry_price if position_size > 0 else avg_entry_price - current_price
            price_diff_ticks = price_diff / tick_size if tick_size > 0 else 0
            tick_pnl = price_diff_ticks * tick_value * abs(position_size)
            
            # Calculate market value
            market_value = abs(position_size) * current_price * point_value
            
            # Calculate total realized P&L from all closed positions
            total_realized_pnl = group['realized_pnl'].sum()
            
            positions_summary.append({
                'account_name': account,
                'symbol': symbol,
                'position_type': position_type,
                'position_size': abs(position_size),
                'avg_entry_price': avg_entry_price,
                'current_price': current_price,
                'market_value': market_value,
                'unrealized_pnl': unrealized_pnl,
                'tick_pnl': tick_pnl,
                'total_realized_pnl': total_realized_pnl,
                'point_value': point_value,
                'tick_size': tick_size,
                'tick_value': tick_value,
                'last_trade_date': final_trade['trade_date']
            })
        
        return pd.DataFrame(positions_summary)
    
    def get_futures_trade_history(self) -> pd.DataFrame:
        """Get detailed futures trade history with position tracking."""
        trades_df = self.get_futures_trades()
        if trades_df.empty:
            return pd.DataFrame()
        
        return self.calculate_position_tracking(trades_df)
    
    def calculate_futures_performance(self) -> Dict[str, Any]:
        """Calculate comprehensive futures performance metrics."""
        trades_df = self.get_futures_trades()
        if trades_df.empty:
            return {}
        
        # Calculate position tracking
        trades_df = self.calculate_position_tracking(trades_df)
        
        # Get all closed positions (realized P&L)
        closed_trades = trades_df[trades_df['realized_pnl'] != 0]
        
        # Get all open positions (unrealized P&L)
        open_positions = trades_df[trades_df['position_size'] != 0]
        
        # Calculate metrics
        total_realized_pnl = closed_trades['realized_pnl'].sum()
        total_unrealized_pnl = open_positions['unrealized_pnl'].sum() if not open_positions.empty else 0
        total_commissions = trades_df['commission'].sum()
        
        # Win/Loss analysis
        winning_trades = closed_trades[closed_trades['realized_pnl'] > 0]
        losing_trades = closed_trades[closed_trades['realized_pnl'] < 0]
        
        win_rate = len(winning_trades) / len(closed_trades) * 100 if len(closed_trades) > 0 else 0
        avg_win = winning_trades['realized_pnl'].mean() if len(winning_trades) > 0 else 0
        avg_loss = losing_trades['realized_pnl'].mean() if len(losing_trades) > 0 else 0
        
        # Profit factor
        total_wins = winning_trades['realized_pnl'].sum() if len(winning_trades) > 0 else 0
        total_losses = abs(losing_trades['realized_pnl'].sum()) if len(losing_trades) > 0 else 0
        profit_factor = total_wins / total_losses if total_losses > 0 else 0
        
        return {
            'total_realized_pnl': total_realized_pnl,
            'total_unrealized_pnl': total_unrealized_pnl,
            'net_pnl': total_realized_pnl + total_unrealized_pnl - total_commissions,
            'total_commissions': total_commissions,
            'win_rate': round(win_rate, 2),
            'avg_win': round(avg_win, 2),
            'avg_loss': round(avg_loss, 2),
            'profit_factor': round(profit_factor, 2),
            'total_trades': len(trades_df),
            'closed_trades': len(closed_trades),
            'open_positions': len(open_positions),
            'largest_win': round(winning_trades['realized_pnl'].max(), 2) if len(winning_trades) > 0 else 0,
            'largest_loss': round(losing_trades['realized_pnl'].min(), 2) if len(losing_trades) > 0 else 0
        }
