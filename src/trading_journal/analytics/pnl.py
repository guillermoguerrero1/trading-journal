"""P&L calculations for Trading Journal."""

import pandas as pd
from typing import Dict, Any


def calculate_unrealized_pnl(positions_df: pd.DataFrame) -> pd.DataFrame:
    """Calculate unrealized P&L for positions."""
    df = positions_df.copy()
    
    # Ensure numeric types
    numeric_cols = ['quantity', 'avg_price', 'last_price', 'point_value', 'tick_value', 'tick_size']
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
    
    # Calculate unrealized P&L based on asset class
    df['unrealized_pnl'] = 0.0
    
    # Stock P&L
    stock_mask = df['asset_class'] == 'Stock'
    df.loc[stock_mask, 'unrealized_pnl'] = (
        df.loc[stock_mask, 'quantity'] * 
        (df.loc[stock_mask, 'last_price'] - df.loc[stock_mask, 'avg_price'])
    )
    
    # Futures P&L
    futures_mask = df['asset_class'] == 'Futures'
    df.loc[futures_mask, 'unrealized_pnl'] = (
        df.loc[futures_mask, 'quantity'] * 
        (df.loc[futures_mask, 'last_price'] - df.loc[futures_mask, 'avg_price']) *
        df.loc[futures_mask, 'point_value']
    )
    
    # Options P&L
    options_mask = df['asset_class'] == 'Options'
    df.loc[options_mask, 'unrealized_pnl'] = (
        df.loc[options_mask, 'quantity'] * 
        (df.loc[options_mask, 'last_price'] - df.loc[options_mask, 'avg_price']) *
        100  # Standard options contract size
    )
    
    return df


def calculate_realized_pnl(trades_df: pd.DataFrame) -> Dict[str, Any]:
    """Calculate realized P&L from trade history."""
    if trades_df.empty:
        return {'total_realized_pnl': 0, 'by_symbol': {}}
    
    # Group by symbol and calculate realized P&L
    realized_pnl = {}
    
    for symbol in trades_df['symbol'].unique():
        symbol_trades = trades_df[trades_df['symbol'] == symbol].copy()
        symbol_trades = symbol_trades.sort_values('trade_date')
        
        # Calculate FIFO realized P&L
        buy_trades = symbol_trades[symbol_trades['trade_type'] == 'BUY'].copy()
        sell_trades = symbol_trades[symbol_trades['trade_type'] == 'SELL'].copy()
        
        total_realized = 0.0
        
        for _, sell_trade in sell_trades.iterrows():
            remaining_sell_qty = sell_trade['quantity']
            
            for _, buy_trade in buy_trades.iterrows():
                if remaining_sell_qty <= 0:
                    break
                
                available_buy_qty = buy_trade['quantity']
                qty_to_close = min(remaining_sell_qty, available_buy_qty)
                
                # Calculate P&L for this portion
                pnl = qty_to_close * (sell_trade['price'] - buy_trade['price'])
                total_realized += pnl
                
                # Update quantities
                remaining_sell_qty -= qty_to_close
                buy_trades.loc[buy_trade.name, 'quantity'] -= qty_to_close
        
        realized_pnl[symbol] = total_realized
    
    total_realized_pnl = sum(realized_pnl.values())
    
    return {
        'total_realized_pnl': total_realized_pnl,
        'by_symbol': realized_pnl
    }

