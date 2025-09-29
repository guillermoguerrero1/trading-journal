#!/usr/bin/env python3
"""Complete demonstration of enhanced Google Sheets features."""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.trading_journal.integrations.enhanced_google_sheets import EnhancedGoogleSheetsService
from src.trading_journal.integrations.realtime_sync import RealTimeSyncService, SyncConfig
from src.trading_journal.integrations.validation_engine import ValidationEngine
from src.trading_journal.integrations.chart_generator import ChartGenerator
from src.trading_journal.integrations.conditional_formatting import ConditionalFormatter
from src.trading_journal.integrations.portfolio_manager import PortfolioManager
from config.settings import TradingJournalConfig


def demo_enhanced_features():
    """Demonstrate all enhanced Google Sheets features."""
    print("🚀 ENHANCED GOOGLE SHEETS COMPLETE DEMO")
    print("=" * 80)
    
    # Load configuration
    config = TradingJournalConfig.from_legacy_config()
    
    # Get spreadsheet ID
    spreadsheet_id = input("Enter your Google Spreadsheet ID: ").strip()
    if not spreadsheet_id:
        print("❌ Spreadsheet ID is required")
        return
    
    try:
        # Initialize enhanced service
        enhanced_service = EnhancedGoogleSheetsService(
            config.credentials_file,
            spreadsheet_id
        )
        
        print(f"\n📊 Working with spreadsheet: {spreadsheet_id}")
        
        # 1. Setup Enhanced Sheets
        print("\n" + "="*50)
        print("1. SETTING UP ENHANCED SHEETS")
        print("="*50)
        
        setup_results = enhanced_service.setup_enhanced_sheets()
        print(f"✅ Enhanced sheets setup complete!")
        for sheet_name, result in setup_results.items():
            print(f"   📋 {sheet_name}: {result['status']}")
        
        # 2. Advanced Validation
        print("\n" + "="*50)
        print("2. ADVANCED VALIDATION ENGINE")
        print("="*50)
        
        validation_engine = ValidationEngine()
        print(f"✅ Validation engine initialized with {len(validation_engine.rules)} rules")
        
        # Demo validation
        test_data = {
            'date': '2024-12-25',
            'symbol': 'AAPL',
            'asset_class': 'Stock',
            'trade_type': 'BUY',
            'quantity': '100',
            'price': '150.00',
            'commission': '1.00'
        }
        
        validation_results = validation_engine.validate_row(test_data)
        print(f"✅ Validation test: {len(validation_results)} issues found")
        for result in validation_results:
            print(f"   {result.severity.value}: {result.message}")
        
        # 3. Real-time Sync
        print("\n" + "="*50)
        print("3. REAL-TIME SYNC SERVICE")
        print("="*50)
        
        sync_config = SyncConfig(
            sync_interval=30,
            auto_resolve_conflicts=True,
            backup_before_sync=True,
            validate_data=True
        )
        
        realtime_sync = RealTimeSyncService(
            config.credentials_file,
            spreadsheet_id,
            config.database_path,
            sync_config
        )
        
        print("✅ Real-time sync service initialized")
        
        # Demo sync
        sync_result = realtime_sync.sync_now()
        print(f"✅ Sync completed: {sync_result.status.value}")
        print(f"   Rows processed: {sync_result.rows_processed}")
        print(f"   Execution time: {sync_result.execution_time:.2f}s")
        
        # 4. Chart Generation
        print("\n" + "="*50)
        print("4. AUTOMATED CHART GENERATION")
        print("="*50)
        
        chart_generator = ChartGenerator(enhanced_service)
        
        # Create performance charts
        performance_charts = chart_generator.create_performance_chart(config.database_path)
        print(f"✅ Performance charts created: {performance_charts['charts_created']}")
        
        # Create portfolio charts
        portfolio_charts = chart_generator.create_portfolio_chart(config.database_path)
        print(f"✅ Portfolio charts created: {portfolio_charts['charts_created']}")
        
        # Create analytics charts
        analytics_charts = chart_generator.create_analytics_chart(config.database_path)
        print(f"✅ Analytics charts created: {analytics_charts['charts_created']}")
        
        # 5. Conditional Formatting
        print("\n" + "="*50)
        print("5. CONDITIONAL FORMATTING")
        print("="*50)
        
        formatter = ConditionalFormatter(enhanced_service)
        
        # Apply formatting to trades sheet
        trades_formatting = formatter.apply_performance_formatting("Trades")
        print(f"✅ Trades formatting applied: {trades_formatting['rules_applied']} rules")
        
        # Apply formatting to dashboard
        dashboard_formatting = formatter.apply_dashboard_formatting("Dashboard")
        print(f"✅ Dashboard formatting applied: {dashboard_formatting['rules_applied']} rules")
        
        # Apply formatting to analysis
        analysis_formatting = formatter.apply_analysis_formatting("Analysis")
        print(f"✅ Analysis formatting applied: {analysis_formatting['rules_applied']} rules")
        
        # 6. Portfolio Management
        print("\n" + "="*50)
        print("6. PORTFOLIO MANAGEMENT SYSTEM")
        print("="*50)
        
        portfolio_manager = PortfolioManager(enhanced_service, config.database_path)
        
        # Setup portfolio system
        portfolio_setup = portfolio_manager.setup_portfolio_system()
        print(f"✅ Portfolio system setup: {portfolio_setup['sheets_created']} sheets created")
        
        # Refresh portfolio data
        portfolio_refresh = portfolio_manager.refresh_all_portfolio_data()
        print(f"✅ Portfolio data refreshed: {portfolio_refresh['positions_count']} positions")
        
        # 7. Enhanced Sync with Validation
        print("\n" + "="*50)
        print("7. ENHANCED SYNC WITH VALIDATION")
        print("="*50)
        
        enhanced_sync_result = enhanced_service.sync_with_validation(config.database_path)
        print(f"✅ Enhanced sync completed: {enhanced_sync_result['status']}")
        print(f"   Valid rows: {enhanced_sync_result['valid_rows']}")
        print(f"   Validation errors: {enhanced_sync_result['validation_errors']}")
        
        # 8. Auto-sync Demo
        print("\n" + "="*50)
        print("8. AUTO-SYNC DEMONSTRATION")
        print("="*50)
        
        print("🔄 Starting auto-sync for 2 minutes...")
        realtime_sync.start_auto_sync()
        
        # Let it run for a bit
        import time
        time.sleep(5)
        
        # Stop auto-sync
        realtime_sync.stop_auto_sync()
        print("✅ Auto-sync demo completed")
        
        # Final Summary
        print("\n" + "="*80)
        print("🎉 ENHANCED GOOGLE SHEETS DEMO COMPLETE!")
        print("="*80)
        
        print("\n📊 FEATURES DEMONSTRATED:")
        print("✅ Enhanced sheets with validation and formatting")
        print("✅ Advanced validation engine with custom rules")
        print("✅ Real-time synchronization with webhook support")
        print("✅ Automated chart generation and visualization")
        print("✅ Conditional formatting for performance tracking")
        print("✅ Multi-sheet portfolio management system")
        print("✅ Auto-sync with backup and conflict resolution")
        
        print("\n🎯 NEXT STEPS:")
        print("1. Open your Google Sheet to see all the enhancements")
        print("2. Try entering data to see validation in action")
        print("3. Check the portfolio management sheets")
        print("4. View the generated charts and visualizations")
        print("5. Use the enhanced sync for ongoing data management")
        
        print("\n💡 TIPS:")
        print("• Use the validation rules to ensure data quality")
        print("• Enable auto-sync for real-time updates")
        print("• Check the portfolio sheets for comprehensive analysis")
        print("• Use conditional formatting to quickly identify trends")
        print("• Leverage charts for visual performance tracking")
        
    except Exception as e:
        print(f"❌ Demo failed: {e}")
        print("\n🔧 TROUBLESHOOTING:")
        print("  1. Check your Google Sheets credentials")
        print("  2. Verify the spreadsheet ID is correct")
        print("  3. Ensure you have edit access to the spreadsheet")
        print("  4. Check your internet connection")
        print("  5. Verify your database exists and has data")


def demo_validation_rules():
    """Demo the validation rules system."""
    print("\n🧪 VALIDATION RULES DEMONSTRATION")
    print("="*50)
    
    validation_engine = ValidationEngine()
    
    print(f"📋 Available validation rules: {len(validation_engine.rules)}")
    for rule in validation_engine.list_rules():
        print(f"   • {rule['name']}: {rule['type']} ({rule['severity']})")
    
    # Test various data scenarios
    test_cases = [
        {
            'name': 'Valid trade data',
            'data': {
                'date': '2024-12-25',
                'symbol': 'AAPL',
                'asset_class': 'Stock',
                'trade_type': 'BUY',
                'quantity': '100',
                'price': '150.00',
                'commission': '1.00'
            }
        },
        {
            'name': 'Invalid date format',
            'data': {
                'date': '25/12/2024',
                'symbol': 'AAPL',
                'asset_class': 'Stock',
                'trade_type': 'BUY',
                'quantity': '100',
                'price': '150.00',
                'commission': '1.00'
            }
        },
        {
            'name': 'Invalid asset class',
            'data': {
                'date': '2024-12-25',
                'symbol': 'AAPL',
                'asset_class': 'Crypto',
                'trade_type': 'BUY',
                'quantity': '100',
                'price': '150.00',
                'commission': '1.00'
            }
        },
        {
            'name': 'Negative quantity',
            'data': {
                'date': '2024-12-25',
                'symbol': 'AAPL',
                'asset_class': 'Stock',
                'trade_type': 'BUY',
                'quantity': '-100',
                'price': '150.00',
                'commission': '1.00'
            }
        },
        {
            'name': 'Missing options data',
            'data': {
                'date': '2024-12-25',
                'symbol': 'AAPL',
                'asset_class': 'Options',
                'trade_type': 'BUY',
                'quantity': '100',
                'price': '150.00',
                'commission': '1.00',
                'strike_price': '',
                'expiration_date': ''
            }
        }
    ]
    
    for test_case in test_cases:
        print(f"\n🔍 Testing: {test_case['name']}")
        results = validation_engine.validate_row(test_case['data'])
        
        if results:
            print(f"   ❌ {len(results)} validation issues found:")
            for result in results:
                print(f"      {result.severity.value}: {result.message}")
                if result.suggestion:
                    print(f"         💡 {result.suggestion}")
        else:
            print("   ✅ All validations passed")


if __name__ == "__main__":
    demo_enhanced_features()
    demo_validation_rules()
    
    print("\n🎊 ENHANCED GOOGLE SHEETS READY!")
    print("Your trading journal now has enterprise-grade")
    print("Google Sheets integration with advanced features!")

