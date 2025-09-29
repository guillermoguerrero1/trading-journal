"""Analysis Dashboard for comprehensive trading analytics."""

import sqlite3
import pandas as pd
from typing import Dict, List, Any
from datetime import datetime
from .performance_analytics import PerformanceAnalytics


class AnalysisDashboard:
    """Comprehensive analysis dashboard for trading journal."""
    
    def __init__(self, db_path: str):
        self.db_path = db_path
        self.analytics = PerformanceAnalytics(db_path)
    
    def generate_analysis_report(self) -> Dict[str, Any]:
        """Generate comprehensive analysis report."""
        print("📊 GENERATING COMPREHENSIVE ANALYSIS REPORT")
        print("=" * 60)
        
        # Get all analysis components
        performance = self.analytics.get_comprehensive_performance()
        time_analysis = self.analytics.get_time_based_analysis()
        symbol_analysis = self.analytics.get_symbol_analysis()
        risk_analysis = self.analytics.get_risk_analysis()
        
        return {
            'performance': performance,
            'time_analysis': time_analysis,
            'symbol_analysis': symbol_analysis,
            'risk_analysis': risk_analysis,
            'generated_at': datetime.now().isoformat()
        }
    
    def display_performance_summary(self, performance: Dict[str, Any]) -> None:
        """Display performance summary."""
        print("\n🎯 PERFORMANCE SUMMARY")
        print("-" * 40)
        print(f"Total Realized P&L: ${performance['total_realized_pnl']:,.2f}")
        print(f"Total Commissions: ${performance['total_commissions']:,.2f}")
        print(f"Net P&L: ${performance['net_pnl']:,.2f}")
        print(f"Overall Win Rate: {performance['overall_win_rate']:.1f}%")
        print(f"Commission Impact: {performance['commission_impact']:.1f}% of gross profit")
        print(f"Total Trades: {performance['total_trades']}")
        print(f"Closed Trades: {performance['closed_trades']}")
        
        # Asset class breakdown
        print(f"\n📊 ASSET CLASS BREAKDOWN:")
        futures_perf = performance['futures_performance']
        options_perf = performance['options_performance']
        basic_perf = performance['basic_performance']
        
        print(f"  Futures: {futures_perf['total_trades']} trades, ${futures_perf['total_realized_pnl']:,.2f} P&L")
        print(f"  Options: {options_perf['total_trades']} trades, ${options_perf['total_realized_pnl']:,.2f} P&L")
        print(f"  Stocks/ETFs: {basic_perf['total_trades']} trades, ${basic_perf['total_realized_pnl']:,.2f} P&L")
    
    def display_time_analysis(self, time_analysis: Dict[str, Any]) -> None:
        """Display time-based analysis."""
        if not time_analysis:
            print("\n⏰ TIME ANALYSIS: No data available")
            return
        
        print("\n⏰ TIME-BASED ANALYSIS")
        print("-" * 40)
        print(f"Total Trading Days: {time_analysis.get('total_trading_days', 0)}")
        print(f"Profitable Days: {time_analysis.get('profitable_days', 0)}")
        print(f"Daily Win Rate: {time_analysis.get('daily_win_rate', 0):.1f}%")
        
        best_day = time_analysis.get('best_day', {})
        worst_day = time_analysis.get('worst_day', {})
        
        if best_day:
            print(f"Best Day: {best_day.get('date', 'N/A')} - ${best_day.get('net_pnl', 0):,.2f}")
        if worst_day:
            print(f"Worst Day: {worst_day.get('date', 'N/A')} - ${worst_day.get('net_pnl', 0):,.2f}")
        
        # Monthly performance
        monthly_perf = time_analysis.get('monthly_performance', [])
        if monthly_perf:
            print(f"\n📅 MONTHLY PERFORMANCE:")
            for month_data in monthly_perf:
                month = month_data.get('month', 'N/A')
                pnl = month_data.get('net_pnl', 0)
                print(f"  {month}: ${pnl:,.2f}")
    
    def display_symbol_analysis(self, symbol_analysis: Dict[str, Any]) -> None:
        """Display symbol performance analysis."""
        if not symbol_analysis:
            print("\n📈 SYMBOL ANALYSIS: No data available")
            return
        
        print("\n📈 SYMBOL PERFORMANCE ANALYSIS")
        print("-" * 40)
        
        symbol_perf = symbol_analysis.get('symbol_performance', [])
        if symbol_perf:
            print("Top Performers:")
            for i, symbol_data in enumerate(symbol_perf[:5]):  # Top 5
                symbol = symbol_data.get('symbol', 'N/A')
                pnl = symbol_data.get('realized_pnl', 0)
                trades = symbol_data.get('total_trades', 0)
                win_rate = symbol_data.get('win_rate', 0)
                print(f"  {i+1}. {symbol}: ${pnl:,.2f} ({trades} trades, {win_rate:.1f}% win rate)")
        
        best_performer = symbol_analysis.get('best_performer', {})
        worst_performer = symbol_analysis.get('worst_performer', {})
        
        if best_performer:
            print(f"\n🏆 Best Performer: {best_performer.get('symbol', 'N/A')} - ${best_performer.get('realized_pnl', 0):,.2f}")
        if worst_performer:
            print(f"📉 Worst Performer: {worst_performer.get('symbol', 'N/A')} - ${worst_performer.get('realized_pnl', 0):,.2f}")
    
    def display_risk_analysis(self, risk_analysis: Dict[str, Any]) -> None:
        """Display risk analysis."""
        if not risk_analysis:
            print("\n⚠️ RISK ANALYSIS: No data available")
            return
        
        print("\n⚠️ RISK ANALYSIS")
        print("-" * 40)
        print(f"Maximum Drawdown: ${risk_analysis.get('max_drawdown', 0):,.2f}")
        print(f"Max Drawdown %: {risk_analysis.get('max_drawdown_pct', 0):.1f}%")
        print(f"Volatility (Annualized): {risk_analysis.get('volatility', 0):.1f}%")
        print(f"Sharpe Ratio: {risk_analysis.get('sharpe_ratio', 0):.2f}")
        print(f"Average Daily Return: ${risk_analysis.get('avg_daily_return', 0):,.2f}")
        print(f"Best Day: ${risk_analysis.get('best_day', 0):,.2f}")
        print(f"Worst Day: ${risk_analysis.get('worst_day', 0):,.2f}")
        print(f"Max Consecutive Winning Days: {risk_analysis.get('consecutive_winning_days', 0)}")
        print(f"Max Consecutive Losing Days: {risk_analysis.get('consecutive_losing_days', 0)}")
    
    def display_complete_analysis(self) -> None:
        """Display complete analysis report."""
        report = self.generate_analysis_report()
        
        self.display_performance_summary(report['performance'])
        self.display_time_analysis(report['time_analysis'])
        self.display_symbol_analysis(report['symbol_analysis'])
        self.display_risk_analysis(report['risk_analysis'])
        
        print(f"\n📊 Analysis generated at: {report['generated_at']}")
        print("=" * 60)
    
    def export_analysis_to_csv(self, filename: str = None) -> str:
        """Export analysis data to CSV files."""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"trading_analysis_{timestamp}"
        
        report = self.generate_analysis_report()
        
        # Export performance summary
        perf_df = pd.DataFrame([report['performance']])
        perf_df.to_csv(f"{filename}_performance.csv", index=False)
        
        # Export time analysis
        if report['time_analysis'] and report['time_analysis'].get('daily_performance'):
            time_df = pd.DataFrame(report['time_analysis']['daily_performance'])
            time_df.to_csv(f"{filename}_daily_performance.csv", index=False)
        
        # Export symbol analysis
        if report['symbol_analysis'] and report['symbol_analysis'].get('symbol_performance'):
            symbol_df = pd.DataFrame(report['symbol_analysis']['symbol_performance'])
            symbol_df.to_csv(f"{filename}_symbol_performance.csv", index=False)
        
        print(f"📁 Analysis exported to {filename}_*.csv files")
        return filename


