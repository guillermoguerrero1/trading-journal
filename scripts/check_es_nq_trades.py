#!/usr/bin/env python3
"""Check ES and NQ trades to understand the position tracking issues."""

import sqlite3
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.settings import TradingJournalConfig

def check_es_nq_trades():
    """Check ES and NQ trades and their position calculations."""
    print("🔍 Checking ES and NQ Trades")
    print("=" * 50)
    
    # Load configuration
    config = TradingJournalConfig.from_legacy_config()
    
    # Connect to database
    conn = sqlite3.connect(config.database_path)
    cursor = conn.cursor()
    
    # Get ES trades
    print("\n📊 ES Trades:")
    print("-" * 30)
    cursor.execute('''
        SELECT t.trade_id, t.trade_type, t.quantity, t.price, t.commission, t.trade_date, t.notes
        FROM trades t 
        JOIN instruments i ON t.instrument_id = i.instrument_id 
        WHERE i.symbol = 'ES' 
        ORDER BY t.trade_date, t.created_at
    ''')
    
    es_trades = cursor.fetchall()
    for trade in es_trades:
        trade_id, trade_type, quantity, price, commission, trade_date, notes = trade
        print(f"ID:{trade_id} {trade_type} {quantity} @ ${price:.2f} (Comm:${commission:.2f}) - {trade_date} - {notes}")
    
    # Get NQ trades
    print("\n📊 NQ Trades:")
    print("-" * 30)
    cursor.execute('''
        SELECT t.trade_id, t.trade_type, t.quantity, t.price, t.commission, t.trade_date, t.notes
        FROM trades t 
        JOIN instruments i ON t.instrument_id = i.instrument_id 
        WHERE i.symbol = 'NQ' 
        ORDER BY t.trade_date, t.created_at
    ''')
    
    nq_trades = cursor.fetchall()
    for trade in nq_trades:
        trade_id, trade_type, quantity, price, commission, trade_date, notes = trade
        print(f"ID:{trade_id} {trade_type} {quantity} @ ${price:.2f} (Comm:${commission:.2f}) - {trade_date} - {notes}")
    
    # Calculate ES position manually
    print("\n🔢 ES Position Calculation:")
    print("-" * 30)
    es_position = 0
    es_total_cost = 0
    es_avg_price = 0
    es_realized_pnl = 0
    
    for trade in es_trades:
        trade_id, trade_type, quantity, price, commission, trade_date, notes = trade
        if trade_type == 'BUY':
            if es_position >= 0:
                # Adding to long position
                es_total_cost += quantity * price
                es_position += quantity
                es_avg_price = es_total_cost / es_position if es_position > 0 else 0
                print(f"  BUY: Position now {es_position} @ avg ${es_avg_price:.2f}")
            else:
                # Closing short position
                close_qty = min(quantity, abs(es_position))
                remaining_qty = quantity - close_qty
                
                # Calculate P&L for closed short position
                pnl = close_qty * (es_avg_price - price) * 50  # ES point value
                es_realized_pnl += pnl
                print(f"  BUY: Closed {close_qty} short, P&L: ${pnl:.2f}, Total realized: ${es_realized_pnl:.2f}")
                
                es_position += close_qty
                if remaining_qty > 0:
                    es_total_cost = remaining_qty * price
                    es_position = remaining_qty
                    es_avg_price = price
                    print(f"  BUY: Opened {remaining_qty} long @ ${price:.2f}")
        
        elif trade_type == 'SELL':
            if es_position <= 0:
                # Adding to short position
                es_total_cost += quantity * price
                es_position -= quantity
                es_avg_price = es_total_cost / abs(es_position) if es_position < 0 else 0
                print(f"  SELL: Position now {es_position} @ avg ${es_avg_price:.2f}")
            else:
                # Closing long position
                close_qty = min(quantity, es_position)
                remaining_qty = quantity - close_qty
                
                # Calculate P&L for closed long position
                pnl = close_qty * (price - es_avg_price) * 50  # ES point value
                es_realized_pnl += pnl
                print(f"  SELL: Closed {close_qty} long, P&L: ${pnl:.2f}, Total realized: ${es_realized_pnl:.2f}")
                
                es_position -= close_qty
                if remaining_qty > 0:
                    es_total_cost = remaining_qty * price
                    es_position = -remaining_qty
                    es_avg_price = price
                    print(f"  SELL: Opened {remaining_qty} short @ ${price:.2f}")
    
    print(f"\nES Final Position: {es_position}")
    print(f"ES Realized P&L: ${es_realized_pnl:.2f}")
    
    # Calculate NQ position manually
    print("\n🔢 NQ Position Calculation:")
    print("-" * 30)
    nq_position = 0
    nq_total_cost = 0
    nq_avg_price = 0
    nq_realized_pnl = 0
    
    for trade in nq_trades:
        trade_id, trade_type, quantity, price, commission, trade_date, notes = trade
        if trade_type == 'BUY':
            if nq_position >= 0:
                # Adding to long position
                nq_total_cost += quantity * price
                nq_position += quantity
                nq_avg_price = nq_total_cost / nq_position if nq_position > 0 else 0
                print(f"  BUY: Position now {nq_position} @ avg ${nq_avg_price:.2f}")
            else:
                # Closing short position
                close_qty = min(quantity, abs(nq_position))
                remaining_qty = quantity - close_qty
                
                # Calculate P&L for closed short position
                pnl = close_qty * (nq_avg_price - price) * 20  # NQ point value
                nq_realized_pnl += pnl
                print(f"  BUY: Closed {close_qty} short, P&L: ${pnl:.2f}, Total realized: ${nq_realized_pnl:.2f}")
                
                nq_position += close_qty
                if remaining_qty > 0:
                    nq_total_cost = remaining_qty * price
                    nq_position = remaining_qty
                    nq_avg_price = price
                    print(f"  BUY: Opened {remaining_qty} long @ ${price:.2f}")
        
        elif trade_type == 'SELL':
            if nq_position <= 0:
                # Adding to short position
                nq_total_cost += quantity * price
                nq_position -= quantity
                nq_avg_price = nq_total_cost / abs(nq_position) if nq_position < 0 else 0
                print(f"  SELL: Position now {nq_position} @ avg ${nq_avg_price:.2f}")
            else:
                # Closing long position
                close_qty = min(quantity, nq_position)
                remaining_qty = quantity - close_qty
                
                # Calculate P&L for closed long position
                pnl = close_qty * (price - nq_avg_price) * 20  # NQ point value
                nq_realized_pnl += pnl
                print(f"  SELL: Closed {close_qty} long, P&L: ${pnl:.2f}, Total realized: ${nq_realized_pnl:.2f}")
                
                nq_position -= close_qty
                if remaining_qty > 0:
                    nq_total_cost = remaining_qty * price
                    nq_position = -remaining_qty
                    nq_avg_price = price
                    print(f"  SELL: Opened {remaining_qty} short @ ${price:.2f}")
    
    print(f"\nNQ Final Position: {nq_position}")
    print(f"NQ Realized P&L: ${nq_realized_pnl:.2f}")
    
    conn.close()

if __name__ == "__main__":
    check_es_nq_trades()


