#!/usr/bin/env python3
"""Quick analysis script for immediate insights."""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.trading_journal.analytics.analysis_dashboard import AnalysisDashboard
from config.settings import TradingJournalConfig


def quick_analysis():
    """Run quick analysis and display key insights."""
    print("⚡ QUICK TRADING ANALYSIS")
    print("=" * 50)
    
    # Load configuration
    config = TradingJournalConfig.from_legacy_config()
    
    # Create analysis dashboard
    dashboard = AnalysisDashboard(config.database_path)
    
    # Generate report
    report = dashboard.generate_analysis_report()
    
    # Display key insights
    performance = report['performance']
    time_analysis = report['time_analysis']
    symbol_analysis = report['symbol_analysis']
    risk_analysis = report['risk_analysis']
    
    print(f"\n💰 QUICK SUMMARY:")
    print(f"Net P&L: ${performance['net_pnl']:,.2f}")
    print(f"Win Rate: {performance['overall_win_rate']:.1f}%")
    print(f"Total Trades: {performance['total_trades']}")
    
    if time_analysis and time_analysis.get('daily_performance'):
        print(f"Trading Days: {time_analysis['total_trading_days']}")
        print(f"Daily Win Rate: {time_analysis['daily_win_rate']:.1f}%")
    
    if symbol_analysis and symbol_analysis.get('best_performer'):
        best = symbol_analysis['best_performer']
        print(f"Best Performer: {best['symbol']} (${best['realized_pnl']:,.2f})")
    
    if risk_analysis:
        print(f"Max Drawdown: ${risk_analysis['max_drawdown']:,.2f}")
        print(f"Sharpe Ratio: {risk_analysis['sharpe_ratio']:.2f}")
    
    print("\n" + "="*50)


if __name__ == "__main__":
    quick_analysis()


