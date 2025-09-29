#!/usr/bin/env python3
"""Interactive Analysis Dashboard for Trading Journal."""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.trading_journal.analytics.analysis_dashboard import AnalysisDashboard
from config.settings import TradingJournalConfig


def main():
    """Main analysis dashboard interface."""
    print("🚀 TRADING JOURNAL - ANALYSIS DASHBOARD")
    print("=" * 60)
    
    # Load configuration
    config = TradingJournalConfig.from_legacy_config()
    
    # Create analysis dashboard
    dashboard = AnalysisDashboard(config.database_path)
    
    while True:
        print("\n📊 ANALYSIS OPTIONS:")
        print("1. Complete Analysis Report")
        print("2. Performance Summary Only")
        print("3. Time-Based Analysis")
        print("4. Symbol Performance Analysis")
        print("5. Risk Analysis")
        print("6. Export Analysis to CSV")
        print("7. Exit")
        
        choice = input("\nSelect an option (1-7): ").strip()
        
        if choice == '1':
            print("\n" + "="*60)
            dashboard.display_complete_analysis()
            
        elif choice == '2':
            print("\n" + "="*60)
            report = dashboard.generate_analysis_report()
            dashboard.display_performance_summary(report['performance'])
            
        elif choice == '3':
            print("\n" + "="*60)
            report = dashboard.generate_analysis_report()
            dashboard.display_time_analysis(report['time_analysis'])
            
        elif choice == '4':
            print("\n" + "="*60)
            report = dashboard.generate_analysis_report()
            dashboard.display_symbol_analysis(report['symbol_analysis'])
            
        elif choice == '5':
            print("\n" + "="*60)
            report = dashboard.generate_analysis_report()
            dashboard.display_risk_analysis(report['risk_analysis'])
            
        elif choice == '6':
            print("\n" + "="*60)
            filename = input("Enter filename (or press Enter for auto-generated): ").strip()
            if not filename:
                filename = None
            dashboard.export_analysis_to_csv(filename)
            
        elif choice == '7':
            print("\n👋 Goodbye!")
            break
            
        else:
            print("❌ Invalid option. Please select 1-7.")
        
        input("\nPress Enter to continue...")


if __name__ == "__main__":
    main()


