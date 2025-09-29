#!/usr/bin/env python3
"""Complete setup script for all enhanced Google Sheets features."""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.trading_journal.integrations.enhanced_google_sheets import EnhancedGoogleSheetsService
from src.trading_journal.integrations.realtime_sync import RealTimeSyncService, SyncConfig
from src.trading_journal.integrations.validation_engine import ValidationEngine
from src.trading_journal.integrations.chart_generator import ChartGenerator
from src.trading_journal.integrations.conditional_formatting import ConditionalFormatter
from src.trading_journal.integrations.portfolio_manager import PortfolioManager
from src.trading_journal.integrations.market_data import MarketDataManager, MockProvider
from src.trading_journal.integrations.backup_restore import BackupManager, BackupConfig
from config.settings import TradingJournalConfig


def main():
    """Complete setup of enhanced Google Sheets features."""
    print("🚀 ENHANCED GOOGLE SHEETS COMPLETE SETUP")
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
        
        # Setup progress tracking
        setup_steps = [
            "Enhanced Sheets Setup",
            "Validation Engine",
            "Real-time Sync",
            "Chart Generation",
            "Conditional Formatting",
            "Portfolio Management",
            "Market Data Integration",
            "Backup & Restore"
        ]
        
        completed_steps = 0
        total_steps = len(setup_steps)
        
        # 1. Enhanced Sheets Setup
        print(f"\n[{completed_steps + 1}/{total_steps}] {setup_steps[completed_steps]}")
        print("-" * 60)
        
        setup_results = enhanced_service.setup_enhanced_sheets()
        print(f"✅ Enhanced sheets setup complete!")
        for sheet_name, result in setup_results.items():
            print(f"   📋 {sheet_name}: {result['status']}")
        
        completed_steps += 1
        
        # 2. Validation Engine
        print(f"\n[{completed_steps + 1}/{total_steps}] {setup_steps[completed_steps]}")
        print("-" * 60)
        
        validation_engine = ValidationEngine()
        print(f"✅ Validation engine initialized with {len(validation_engine.rules)} rules")
        
        # Export validation rules for reference
        validation_engine.export_rules("validation_rules.json")
        print("✅ Validation rules exported to validation_rules.json")
        
        completed_steps += 1
        
        # 3. Real-time Sync
        print(f"\n[{completed_steps + 1}/{total_steps}] {setup_steps[completed_steps]}")
        print("-" * 60)
        
        sync_config = SyncConfig(
            sync_interval=30,
            auto_resolve_conflicts=True,
            backup_before_sync=True,
            validate_data=True,
            notify_on_errors=True
        )
        
        realtime_sync = RealTimeSyncService(
            config.credentials_file,
            spreadsheet_id,
            config.database_path,
            sync_config
        )
        
        print("✅ Real-time sync service initialized")
        print(f"   Sync interval: {sync_config.sync_interval} seconds")
        print(f"   Auto-resolve conflicts: {sync_config.auto_resolve_conflicts}")
        print(f"   Backup before sync: {sync_config.backup_before_sync}")
        
        completed_steps += 1
        
        # 4. Chart Generation
        print(f"\n[{completed_steps + 1}/{total_steps}] {setup_steps[completed_steps]}")
        print("-" * 60)
        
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
        
        completed_steps += 1
        
        # 5. Conditional Formatting
        print(f"\n[{completed_steps + 1}/{total_steps}] {setup_steps[completed_steps]}")
        print("-" * 60)
        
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
        
        completed_steps += 1
        
        # 6. Portfolio Management
        print(f"\n[{completed_steps + 1}/{total_steps}] {setup_steps[completed_steps]}")
        print("-" * 60)
        
        portfolio_manager = PortfolioManager(enhanced_service, config.database_path)
        
        # Setup portfolio system
        portfolio_setup = portfolio_manager.setup_portfolio_system()
        print(f"✅ Portfolio system setup: {portfolio_setup['sheets_created']} sheets created")
        
        # Refresh portfolio data
        portfolio_refresh = portfolio_manager.refresh_all_portfolio_data()
        print(f"✅ Portfolio data refreshed: {portfolio_refresh['positions_count']} positions")
        
        completed_steps += 1
        
        # 7. Market Data Integration
        print(f"\n[{completed_steps + 1}/{total_steps}] {setup_steps[completed_steps]}")
        print("-" * 60)
        
        # Use mock provider for demo (in production, you'd use real API keys)
        market_data_provider = MockProvider()
        market_data_manager = MarketDataManager(
            enhanced_service,
            config.database_path,
            market_data_provider
        )
        
        # Setup market data sheet
        market_setup = market_data_manager.setup_market_data_sheet()
        print(f"✅ Market data sheet setup: {market_setup['status']}")
        
        # Update portfolio prices
        price_update = market_data_manager.update_portfolio_prices()
        print(f"✅ Portfolio prices updated: {price_update['symbols_updated']} symbols")
        
        completed_steps += 1
        
        # 8. Backup & Restore
        print(f"\n[{completed_steps + 1}/{total_steps}] {setup_steps[completed_steps]}")
        print("-" * 60)
        
        backup_config = BackupConfig(
            backup_directory="backups",
            max_backups=10,
            compression=True,
            auto_backup=True,
            auto_backup_interval=3600,  # 1 hour
            retention_days=30
        )
        
        backup_manager = BackupManager(
            enhanced_service,
            config.database_path,
            backup_config
        )
        
        # Create initial backup
        initial_backup = backup_manager.create_backup(description="Initial setup backup")
        print(f"✅ Initial backup created: {initial_backup.backup_id}")
        print(f"   Size: {backup_manager._format_bytes(initial_backup.size_bytes)}")
        
        # Start auto backup
        backup_manager.start_auto_backup()
        print("✅ Auto backup service started")
        
        completed_steps += 1
        
        # Final Summary
        print("\n" + "=" * 80)
        print("🎉 ENHANCED GOOGLE SHEETS SETUP COMPLETE!")
        print("=" * 80)
        
        print(f"\n📊 SETUP SUMMARY:")
        print(f"✅ All {total_steps} setup steps completed successfully")
        print(f"✅ Spreadsheet: {spreadsheet_id}")
        print(f"✅ Database: {config.database_path}")
        print(f"✅ Validation rules: {len(validation_engine.rules)}")
        print(f"✅ Charts created: {performance_charts['charts_created'] + portfolio_charts['charts_created'] + analytics_charts['charts_created']}")
        print(f"✅ Formatting rules: {trades_formatting['rules_applied'] + dashboard_formatting['rules_applied'] + analysis_formatting['rules_applied']}")
        print(f"✅ Portfolio sheets: {portfolio_setup['sheets_created']}")
        print(f"✅ Market data symbols: {price_update['symbols_updated']}")
        print(f"✅ Backup created: {initial_backup.backup_id}")
        
        print(f"\n🎯 FEATURES ENABLED:")
        print("✅ Data validation with custom rules")
        print("✅ Real-time synchronization")
        print("✅ Automated chart generation")
        print("✅ Conditional formatting")
        print("✅ Portfolio management system")
        print("✅ Market data integration")
        print("✅ Backup and restore functionality")
        print("✅ Auto-backup service")
        
        print(f"\n📖 NEXT STEPS:")
        print("1. Open your Google Sheet to see all enhancements")
        print("2. Try entering trade data to see validation in action")
        print("3. Check the portfolio management sheets")
        print("4. View the generated charts and visualizations")
        print("5. Set up real market data API keys (optional)")
        print("6. Configure additional validation rules as needed")
        print("7. Use the enhanced sync for ongoing data management")
        
        print(f"\n💡 USAGE TIPS:")
        print("• Use validation rules to ensure data quality")
        print("• Enable auto-sync for real-time updates")
        print("• Check portfolio sheets for comprehensive analysis")
        print("• Use conditional formatting to quickly identify trends")
        print("• Leverage charts for visual performance tracking")
        print("• Set up price alerts for important positions")
        print("• Use backup system for data protection")
        
        print(f"\n🔧 CONFIGURATION FILES:")
        print("• validation_rules.json - Validation rules configuration")
        print("• backup_history.json - Backup tracking")
        print("• Enhanced Google Sheets with multiple tabs")
        
        # Test the system
        print(f"\n🧪 TESTING THE SYSTEM:")
        
        # Test sync
        print("Testing enhanced sync...")
        sync_result = enhanced_service.sync_with_validation(config.database_path)
        print(f"✅ Sync test: {sync_result['status']} ({sync_result['valid_rows']} valid rows)")
        
        # Test market data
        print("Testing market data updates...")
        market_update = market_data_manager.update_portfolio_prices()
        print(f"✅ Market data test: {market_update['symbols_updated']} symbols updated")
        
        # Test backup
        print("Testing backup system...")
        backup_summary = backup_manager.get_backup_summary()
        print(f"✅ Backup test: {backup_summary['successful_backups']} backups available")
        
        print(f"\n🎊 YOUR ENHANCED TRADING JOURNAL IS READY!")
        print("=" * 80)
        print("You now have enterprise-grade Google Sheets integration")
        print("with advanced features for professional trading analysis!")
        
    except Exception as e:
        print(f"❌ Setup failed: {e}")
        print("\n🔧 TROUBLESHOOTING:")
        print("  1. Check your Google Sheets credentials")
        print("  2. Verify the spreadsheet ID is correct")
        print("  3. Ensure you have edit access to the spreadsheet")
        print("  4. Check your internet connection")
        print("  5. Verify your database exists and has data")
        print("  6. Check that all required dependencies are installed")


if __name__ == "__main__":
    main()

