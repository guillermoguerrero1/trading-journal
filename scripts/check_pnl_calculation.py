#!/usr/bin/env python3
"""Check the P&L calculation to understand why it's showing -61.7."""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.trading_journal.integrations.auth import GoogleSheetsAuth
from config.settings import TradingJournalConfig


def check_pnl_calculation():
    """Check the P&L calculation logic."""
    print("INVESTIGATING P&L CALCULATION:")
    print("=" * 50)
    
    config = TradingJournalConfig.from_legacy_config()
    auth = GoogleSheetsAuth(config.credentials_file)
    service = auth.service
    spreadsheet_id = "1tSF7kNzyQZu049weYbYzOo5-lf9HXFMLh9IQO7NxHPw"
    
    # Get all trade data
    result = service.spreadsheets().values().get(
        spreadsheetId=spreadsheet_id,
        range='Trades!A1:L15'
    ).execute()
    values = result.get('values', [])
    
    print("TRADE DATA ANALYSIS:")
    print("-" * 30)
    
    total_buy_value = 0
    total_sell_value = 0
    
    for i, row in enumerate(values):
        if i == 0:
            print(f"Headers: {row}")
            continue
            
        if len(row) >= 8:
            date = row[0] if len(row) > 0 else ''
            symbol = row[2] if len(row) > 2 else ''
            trade_type = row[4] if len(row) > 4 else ''
            quantity = float(row[5]) if len(row) > 5 and row[5] else 0
            price = float(row[6]) if len(row) > 6 and row[6] else 0
            commission = float(row[7]) if len(row) > 7 and row[7] else 0
            
            trade_value = quantity * price
            
            if trade_type == 'BUY':
                total_buy_value += trade_value
                print(f"BUY  {symbol}: {quantity} @ ${price} = ${trade_value:.2f} (comm: ${commission})")
            elif trade_type == 'SELL':
                total_sell_value += trade_value
                print(f"SELL {symbol}: {quantity} @ ${price} = ${trade_value:.2f} (comm: ${commission})")
    
    print("\nCALCULATION BREAKDOWN:")
    print("-" * 30)
    print(f"Total BUY value:  ${total_buy_value:.2f}")
    print(f"Total SELL value: ${total_sell_value:.2f}")
    print(f"Net P&L (SELL - BUY): ${total_sell_value - total_buy_value:.2f}")
    
    # Check what the current formula is calculating
    print(f"\nCURRENT FORMULA ANALYSIS:")
    print("-" * 30)
    print("Formula: =SUMIF(Trades!E:E,\"SELL\",Trades!G:G)-SUMIF(Trades!E:E,\"BUY\",Trades!G:G)")
    print("This sums PRICES, not TRADE VALUES!")
    print("It should be: =SUMIF(Trades!E:E,\"SELL\",Trades!F:F*Trades!G:G)-SUMIF(Trades!E:E,\"BUY\",Trades!F:F*Trades!G:G)")
    
    # Let's calculate the correct P&L
    print(f"\nCORRECT P&L CALCULATION:")
    print("-" * 30)
    
    # Get individual trade analysis
    buy_trades = []
    sell_trades = []
    
    for i, row in enumerate(values[1:], 1):  # Skip header
        if len(row) >= 8:
            symbol = row[2] if len(row) > 2 else ''
            trade_type = row[4] if len(row) > 4 else ''
            quantity = float(row[5]) if len(row) > 5 and row[5] else 0
            price = float(row[6]) if len(row) > 6 and row[6] else 0
            
            if trade_type == 'BUY':
                buy_trades.append({'symbol': symbol, 'quantity': quantity, 'price': price})
            elif trade_type == 'SELL':
                sell_trades.append({'symbol': symbol, 'quantity': quantity, 'price': price})
    
    # Calculate P&L by matching buys and sells
    total_pnl = 0
    print("Trade-by-trade P&L:")
    
    # For each symbol, calculate P&L
    symbols = set([t['symbol'] for t in buy_trades + sell_trades])
    for symbol in symbols:
        symbol_buys = [t for t in buy_trades if t['symbol'] == symbol]
        symbol_sells = [t for t in sell_trades if t['symbol'] == symbol]
        
        # Simple FIFO calculation
        buy_qty = sum(t['quantity'] for t in symbol_buys)
        sell_qty = sum(t['quantity'] for t in symbol_sells)
        
        if buy_qty > 0 and sell_qty > 0:
            # Calculate average buy price
            total_buy_cost = sum(t['quantity'] * t['price'] for t in symbol_buys)
            avg_buy_price = total_buy_cost / buy_qty
            
            # Calculate average sell price
            total_sell_revenue = sum(t['quantity'] * t['price'] for t in symbol_sells)
            avg_sell_price = total_sell_revenue / sell_qty
            
            # P&L for closed positions
            closed_qty = min(buy_qty, sell_qty)
            symbol_pnl = closed_qty * (avg_sell_price - avg_buy_price)
            total_pnl += symbol_pnl
            
            print(f"  {symbol}: {closed_qty} shares @ ${avg_buy_price:.2f} -> ${avg_sell_price:.2f} = ${symbol_pnl:.2f}")
    
    print(f"\nCORRECTED TOTAL P&L: ${total_pnl:.2f}")


if __name__ == "__main__":
    check_pnl_calculation()

