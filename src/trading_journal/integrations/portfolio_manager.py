"""Multi-sheet portfolio management system for Google Sheets."""

import sqlite3
import pandas as pd
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
from dataclasses import dataclass, field
from enum import Enum
import json
from .enhanced_google_sheets import EnhancedGoogleSheetsService
from .conditional_formatting import ConditionalFormatter
from .chart_generator import ChartGenerator


class PortfolioView(Enum):
    """Portfolio view types."""
    OVERVIEW = "overview"
    POSITIONS = "positions"
    PERFORMANCE = "performance"
    RISK = "risk"
    ALLOCATION = "allocation"
    HISTORY = "history"


@dataclass
class Position:
    """Portfolio position data."""
    symbol: str
    asset_class: str
    quantity: float
    avg_price: float
    current_price: float
    market_value: float
    unrealized_pnl: float
    realized_pnl: float
    total_pnl: float
    weight: float
    last_updated: datetime


@dataclass
class PortfolioMetrics:
    """Portfolio performance metrics."""
    total_value: float
    total_cost: float
    unrealized_pnl: float
    realized_pnl: float
    total_return: float
    daily_return: float
    win_rate: float
    sharpe_ratio: float
    max_drawdown: float
    volatility: float
    beta: float


class PortfolioManager:
    """Comprehensive portfolio management system with multi-sheet organization."""
    
    def __init__(self, enhanced_service: EnhancedGoogleSheetsService, db_path: str):
        self.enhanced_service = enhanced_service
        self.db_path = db_path
        self.formatter = ConditionalFormatter(enhanced_service)
        self.chart_generator = ChartGenerator(enhanced_service)
        self.portfolio_sheets = {}
        self.positions = []
        self.metrics = None
    
    def setup_portfolio_system(self) -> Dict[str, Any]:
        """Setup complete portfolio management system."""
        print("🏗️ Setting up portfolio management system...")
        
        results = {}
        
        # Create portfolio sheets
        results['overview'] = self._create_overview_sheet()
        results['positions'] = self._create_positions_sheet()
        results['performance'] = self._create_performance_sheet()
        results['risk'] = self._create_risk_sheet()
        results['allocation'] = self._create_allocation_sheet()
        results['history'] = self._create_history_sheet()
        
        # Apply formatting
        self._apply_portfolio_formatting()
        
        # Generate charts
        self._create_portfolio_charts()
        
        # Update with current data
        self.refresh_all_portfolio_data()
        
        return {
            'sheets_created': len(results),
            'sheets': results,
            'status': 'success'
        }
    
    def refresh_all_portfolio_data(self) -> Dict[str, Any]:
        """Refresh all portfolio data across all sheets."""
        print("🔄 Refreshing portfolio data...")
        
        # Calculate current positions and metrics
        self.positions = self._calculate_current_positions()
        self.metrics = self._calculate_portfolio_metrics()
        
        results = {}
        
        # Update each sheet
        results['overview'] = self._update_overview_sheet()
        results['positions'] = self._update_positions_sheet()
        results['performance'] = self._update_performance_sheet()
        results['risk'] = self._update_risk_sheet()
        results['allocation'] = self._update_allocation_sheet()
        results['history'] = self._update_history_sheet()
        
        return {
            'positions_count': len(self.positions),
            'metrics_calculated': self.metrics is not None,
            'sheets_updated': len(results),
            'status': 'success'
        }
    
    def _create_overview_sheet(self) -> Dict[str, Any]:
        """Create portfolio overview sheet."""
        print("📊 Creating portfolio overview sheet...")
        
        sheet_name = "Portfolio_Overview"
        self._ensure_sheet_exists(sheet_name)
        
        # Overview headers
        headers = [
            ['Portfolio Overview'],
            ['Last Updated: ' + datetime.now().strftime('%Y-%m-%d %H:%M:%S')],
            [''],
            ['Portfolio Summary'],
            ['Metric', 'Value', 'Change', 'Percentage'],
            ['Total Value', '=SUM(Portfolio_Positions!F:F)', '=B6-B7', '=C6/B7*100'],
            ['Previous Value', '0', '', ''],
            ['Total Cost', '=SUM(Portfolio_Positions!G:G)', '', ''],
            ['Unrealized P&L', '=SUM(Portfolio_Positions!H:H)', '', '=B9/B8*100'],
            ['Realized P&L', '=SUM(Portfolio_Positions!I:I)', '', ''],
            ['Total Return', '=B9+B10', '', '=(B9+B10)/B8*100'],
            [''],
            ['Performance Metrics'],
            ['Metric', 'Value'],
            ['Daily Return', '=C6'],
            ['Win Rate', '=COUNTIF(Portfolio_Positions!H:H,">0")/COUNT(Portfolio_Positions!H:H)*100'],
            ['Number of Positions', '=COUNT(Portfolio_Positions!A:A)-1'],
            ['Average Position Size', '=B6/B17'],
            [''],
            ['Asset Allocation'],
            ['Asset Class', 'Value', 'Percentage', 'Count'],
            ['Stocks', '=SUMIF(Portfolio_Positions!B:B,"Stock",Portfolio_Positions!F:F)', '=B22/B6*100', '=COUNTIF(Portfolio_Positions!B:B,"Stock")'],
            ['Futures', '=SUMIF(Portfolio_Positions!B:B,"Futures",Portfolio_Positions!F:F)', '=B23/B6*100', '=COUNTIF(Portfolio_Positions!B:B,"Futures")'],
            ['Options', '=SUMIF(Portfolio_Positions!B:B,"Options",Portfolio_Positions!F:F)', '=B24/B6*100', '=COUNTIF(Portfolio_Positions!B:B,"Options")'],
            ['ETFs', '=SUMIF(Portfolio_Positions!B:B,"ETF",Portfolio_Positions!F:F)', '=B25/B6*100', '=COUNTIF(Portfolio_Positions!B:B,"ETF")']
        ]
        
        self.enhanced_service._update_sheet_range(f'{sheet_name}!A1:D{len(headers)}', headers)
        
        return {
            'sheet_name': sheet_name,
            'headers': len(headers),
            'status': 'success'
        }
    
    def _create_positions_sheet(self) -> Dict[str, Any]:
        """Create positions sheet."""
        print("📈 Creating positions sheet...")
        
        sheet_name = "Portfolio_Positions"
        self._ensure_sheet_exists(sheet_name)
        
        headers = [
            ['Portfolio Positions'],
            ['Last Updated: ' + datetime.now().strftime('%Y-%m-%d %H:%M:%S')],
            [''],
            ['Symbol', 'Asset Class', 'Quantity', 'Avg Price', 'Current Price', 'Market Value', 'Cost Basis', 'Unrealized P&L', 'Realized P&L', 'Total P&L', 'Weight %', 'Last Trade', 'Status']
        ]
        
        self.enhanced_service._update_sheet_range(f'{sheet_name}!A1:M3', headers)
        
        return {
            'sheet_name': sheet_name,
            'headers': len(headers),
            'status': 'success'
        }
    
    def _create_performance_sheet(self) -> Dict[str, Any]:
        """Create performance sheet."""
        print("📊 Creating performance sheet...")
        
        sheet_name = "Portfolio_Performance"
        self._ensure_sheet_exists(sheet_name)
        
        headers = [
            ['Portfolio Performance'],
            ['Last Updated: ' + datetime.now().strftime('%Y-%m-%d %H:%M:%S')],
            [''],
            ['Daily Performance'],
            ['Date', 'Portfolio Value', 'Daily P&L', 'Daily Return %', 'Cumulative Return %'],
            [''],
            ['Monthly Performance'],
            ['Month', 'Starting Value', 'Ending Value', 'Monthly P&L', 'Monthly Return %'],
            [''],
            ['Yearly Performance'],
            ['Year', 'Starting Value', 'Ending Value', 'Yearly P&L', 'Yearly Return %'],
            [''],
            ['Performance Metrics'],
            ['Metric', 'Value', 'Benchmark', 'Outperformance'],
            ['Total Return', '', '', ''],
            ['Annualized Return', '', '', ''],
            ['Volatility', '', '', ''],
            ['Sharpe Ratio', '', '', ''],
            ['Max Drawdown', '', '', ''],
            ['Win Rate', '', '', ''],
            ['Profit Factor', '', '', ''],
            ['Average Win', '', '', ''],
            ['Average Loss', '', '', '']
        ]
        
        self.enhanced_service._update_sheet_range(f'{sheet_name}!A1:D{len(headers)}', headers)
        
        return {
            'sheet_name': sheet_name,
            'headers': len(headers),
            'status': 'success'
        }
    
    def _create_risk_sheet(self) -> Dict[str, Any]:
        """Create risk management sheet."""
        print("⚠️ Creating risk sheet...")
        
        sheet_name = "Portfolio_Risk"
        self._ensure_sheet_exists(sheet_name)
        
        headers = [
            ['Portfolio Risk Management'],
            ['Last Updated: ' + datetime.now().strftime('%Y-%m-%d %H:%M:%S')],
            [''],
            ['Risk Metrics'],
            ['Metric', 'Value', 'Threshold', 'Status'],
            ['Portfolio Value at Risk (1%)', '', '$10,000', ''],
            ['Portfolio Value at Risk (5%)', '', '$25,000', ''],
            ['Maximum Drawdown', '', '20%', ''],
            ['Current Drawdown', '', '', ''],
            ['Portfolio Beta', '', '1.0', ''],
            ['Correlation with Market', '', '0.8', ''],
            [''],
            ['Position Risk'],
            ['Symbol', 'Position Size', 'Risk %', 'Beta', 'VaR', 'Status'],
            [''],
            ['Risk Limits'],
            ['Limit Type', 'Current', 'Limit', 'Status'],
            ['Single Position Size', '', '10%', ''],
            ['Asset Class Concentration', '', '30%', ''],
            ['Sector Concentration', '', '20%', ''],
            ['Daily Loss Limit', '', '$5,000', ''],
            ['Monthly Loss Limit', '', '$25,000', '']
        ]
        
        self.enhanced_service._update_sheet_range(f'{sheet_name}!A1:D{len(headers)}', headers)
        
        return {
            'sheet_name': sheet_name,
            'headers': len(headers),
            'status': 'success'
        }
    
    def _create_allocation_sheet(self) -> Dict[str, Any]:
        """Create allocation sheet."""
        print("📊 Creating allocation sheet...")
        
        sheet_name = "Portfolio_Allocation"
        self._ensure_sheet_exists(sheet_name)
        
        headers = [
            ['Portfolio Allocation'],
            ['Last Updated: ' + datetime.now().strftime('%Y-%m-%d %H:%M:%S')],
            [''],
            ['Asset Class Allocation'],
            ['Asset Class', 'Value', 'Percentage', 'Target %', 'Deviation'],
            [''],
            ['Sector Allocation'],
            ['Sector', 'Value', 'Percentage', 'Target %', 'Deviation'],
            [''],
            ['Geographic Allocation'],
            ['Region', 'Value', 'Percentage', 'Target %', 'Deviation'],
            [''],
            ['Market Cap Allocation'],
            ['Market Cap', 'Value', 'Percentage', 'Target %', 'Deviation'],
            [''],
            ['Top Holdings'],
            ['Symbol', 'Asset Class', 'Value', 'Percentage', 'Weight vs Index'],
            [''],
            ['Rebalancing Recommendations'],
            ['Symbol', 'Current Weight', 'Target Weight', 'Action', 'Amount']
        ]
        
        self.enhanced_service._update_sheet_range(f'{sheet_name}!A1:E{len(headers)}', headers)
        
        return {
            'sheet_name': sheet_name,
            'headers': len(headers),
            'status': 'success'
        }
    
    def _create_history_sheet(self) -> Dict[str, Any]:
        """Create history sheet."""
        print("📜 Creating history sheet...")
        
        sheet_name = "Portfolio_History"
        self._ensure_sheet_exists(sheet_name)
        
        headers = [
            ['Portfolio History'],
            ['Last Updated: ' + datetime.now().strftime('%Y-%m-%d %H:%M:%S')],
            [''],
            ['Trade History'],
            ['Date', 'Symbol', 'Type', 'Quantity', 'Price', 'Commission', 'Total', 'P&L'],
            [''],
            ['Position Changes'],
            ['Date', 'Symbol', 'Previous Quantity', 'New Quantity', 'Change', 'Reason'],
            [''],
            ['Performance History'],
            ['Date', 'Portfolio Value', 'Daily Change', 'Daily Return %', 'Cumulative Return %'],
            [''],
            ['Dividend History'],
            ['Date', 'Symbol', 'Amount', 'Type', 'Tax Status'],
            [''],
            ['Corporate Actions'],
            ['Date', 'Symbol', 'Action', 'Details', 'Impact']
        ]
        
        self.enhanced_service._update_sheet_range(f'{sheet_name}!A1:E{len(headers)}', headers)
        
        return {
            'sheet_name': sheet_name,
            'headers': len(headers),
            'status': 'success'
        }
    
    def _calculate_current_positions(self) -> List[Position]:
        """Calculate current portfolio positions from database."""
        conn = sqlite3.connect(self.db_path)
        
        try:
            # Get current positions
            positions_query = """
                SELECT 
                    i.symbol,
                    i.asset_class,
                    SUM(CASE 
                        WHEN t.trade_type = 'BUY' THEN t.quantity
                        WHEN t.trade_type = 'SELL' THEN -t.quantity
                        ELSE 0 
                    END) as current_quantity,
                    AVG(CASE 
                        WHEN t.trade_type = 'BUY' THEN t.price
                        ELSE NULL 
                    END) as avg_buy_price,
                    COUNT(*) as trade_count,
                    MAX(t.trade_date) as last_trade_date
                FROM trades t
                JOIN instruments i ON t.instrument_id = i.instrument_id
                GROUP BY i.symbol, i.asset_class
                HAVING current_quantity != 0
                ORDER BY ABS(current_quantity) DESC
            """
            
            positions_df = pd.read_sql_query(positions_query, conn)
            
            positions = []
            for _, row in positions_df.iterrows():
                # Calculate position metrics
                quantity = row['current_quantity']
                avg_price = row['avg_buy_price'] if pd.notna(row['avg_buy_price']) else 0
                
                # Mock current price (in real implementation, get from market data)
                current_price = avg_price * 1.02  # Assume 2% gain for demo
                
                market_value = quantity * current_price
                cost_basis = quantity * avg_price
                unrealized_pnl = market_value - cost_basis
                
                position = Position(
                    symbol=row['symbol'],
                    asset_class=row['asset_class'],
                    quantity=quantity,
                    avg_price=avg_price,
                    current_price=current_price,
                    market_value=market_value,
                    unrealized_pnl=unrealized_pnl,
                    realized_pnl=0,  # Would need to calculate from closed positions
                    total_pnl=unrealized_pnl,
                    weight=0,  # Will calculate after we have total portfolio value
                    last_updated=datetime.now()
                )
                positions.append(position)
            
            # Calculate weights
            total_value = sum(pos.market_value for pos in positions)
            for position in positions:
                position.weight = (position.market_value / total_value * 100) if total_value > 0 else 0
            
            return positions
            
        finally:
            conn.close()
    
    def _calculate_portfolio_metrics(self) -> PortfolioMetrics:
        """Calculate portfolio performance metrics."""
        if not self.positions:
            return None
        
        total_value = sum(pos.market_value for pos in self.positions)
        total_cost = sum(pos.quantity * pos.avg_price for pos in self.positions)
        unrealized_pnl = sum(pos.unrealized_pnl for pos in self.positions)
        realized_pnl = sum(pos.realized_pnl for pos in self.positions)
        total_pnl = unrealized_pnl + realized_pnl
        
        total_return = (total_pnl / total_cost * 100) if total_cost > 0 else 0
        daily_return = 0  # Would need historical data to calculate
        
        # Calculate win rate
        winning_positions = sum(1 for pos in self.positions if pos.total_pnl > 0)
        win_rate = (winning_positions / len(self.positions) * 100) if self.positions else 0
        
        return PortfolioMetrics(
            total_value=total_value,
            total_cost=total_cost,
            unrealized_pnl=unrealized_pnl,
            realized_pnl=realized_pnl,
            total_return=total_return,
            daily_return=daily_return,
            win_rate=win_rate,
            sharpe_ratio=0,  # Would need historical data
            max_drawdown=0,  # Would need historical data
            volatility=0,  # Would need historical data
            beta=1.0  # Would need historical data
        )
    
    def _update_overview_sheet(self) -> Dict[str, Any]:
        """Update portfolio overview sheet with current data."""
        sheet_name = "Portfolio_Overview"
        
        if not self.metrics:
            return {'status': 'no_data'}
        
        # Update summary section
        summary_data = [
            ['', str(round(self.metrics.total_value, 2)), '', ''],
            ['', str(round(self.metrics.total_cost, 2)), '', ''],
            ['', str(round(self.metrics.unrealized_pnl, 2)), '', str(round(self.metrics.total_return, 2))],
            ['', str(round(self.metrics.realized_pnl, 2)), '', ''],
            ['', str(round(self.metrics.unrealized_pnl + self.metrics.realized_pnl, 2)), '', ''],
            ['', str(round(self.metrics.daily_return, 2)), '', ''],
            ['', str(round(self.metrics.win_rate, 2)), '', ''],
            ['', str(len(self.positions)), '', ''],
            ['', str(round(self.metrics.total_value / len(self.positions), 2)) if self.positions else '0', '', '']
        ]
        
        self.enhanced_service._update_sheet_range(f'{sheet_name}!B6:D{len(summary_data) + 5}', summary_data)
        
        return {'status': 'success'}
    
    def _update_positions_sheet(self) -> Dict[str, Any]:
        """Update positions sheet with current data."""
        sheet_name = "Portfolio_Positions"
        
        if not self.positions:
            return {'status': 'no_positions'}
        
        # Prepare position data
        position_data = []
        for pos in self.positions:
            position_data.append([
                pos.symbol,
                pos.asset_class,
                str(round(pos.quantity, 2)),
                str(round(pos.avg_price, 2)),
                str(round(pos.current_price, 2)),
                str(round(pos.market_value, 2)),
                str(round(pos.quantity * pos.avg_price, 2)),
                str(round(pos.unrealized_pnl, 2)),
                str(round(pos.realized_pnl, 2)),
                str(round(pos.total_pnl, 2)),
                str(round(pos.weight, 2)),
                pos.last_updated.strftime('%Y-%m-%d'),
                'Active'
            ])
        
        self.enhanced_service._update_sheet_range(f'{sheet_name}!A4:M{len(position_data) + 3}', position_data)
        
        return {'status': 'success', 'positions': len(position_data)}
    
    def _update_performance_sheet(self) -> Dict[str, Any]:
        """Update performance sheet with current data."""
        sheet_name = "Portfolio_Performance"
        
        if not self.metrics:
            return {'status': 'no_data'}
        
        # Update performance metrics
        metrics_data = [
            ['', str(round(self.metrics.total_return, 2)), '', ''],
            ['', '0', '', ''],  # Annualized return
            ['', '0', '', ''],  # Volatility
            ['', '0', '', ''],  # Sharpe ratio
            ['', '0', '', ''],  # Max drawdown
            ['', str(round(self.metrics.win_rate, 2)), '', ''],
            ['', '0', '', ''],  # Profit factor
            ['', '0', '', ''],  # Average win
            ['', '0', '', '']   # Average loss
        ]
        
        self.enhanced_service._update_sheet_range(f'{sheet_name}!B16:D{len(metrics_data) + 15}', metrics_data)
        
        return {'status': 'success'}
    
    def _update_risk_sheet(self) -> Dict[str, Any]:
        """Update risk sheet with current data."""
        sheet_name = "Portfolio_Risk"
        
        if not self.metrics:
            return {'status': 'no_data'}
        
        # Update risk metrics
        risk_data = [
            ['', '0', '', ''],  # VaR 1%
            ['', '0', '', ''],  # VaR 5%
            ['', '0', '', ''],  # Max drawdown
            ['', '0', '', ''],  # Current drawdown
            ['', '1.0', '', ''],  # Portfolio beta
            ['', '0.8', '', '']   # Correlation
        ]
        
        self.enhanced_service._update_sheet_range(f'{sheet_name}!B6:D{len(risk_data) + 5}', risk_data)
        
        return {'status': 'success'}
    
    def _update_allocation_sheet(self) -> Dict[str, Any]:
        """Update allocation sheet with current data."""
        sheet_name = "Portfolio_Allocation"
        
        if not self.positions:
            return {'status': 'no_positions'}
        
        # Calculate asset class allocation
        asset_classes = {}
        for pos in self.positions:
            if pos.asset_class not in asset_classes:
                asset_classes[pos.asset_class] = {'value': 0, 'count': 0}
            asset_classes[pos.asset_class]['value'] += pos.market_value
            asset_classes[pos.asset_class]['count'] += 1
        
        total_value = sum(asset_classes[ac]['value'] for ac in asset_classes)
        
        allocation_data = []
        for asset_class, data in asset_classes.items():
            percentage = (data['value'] / total_value * 100) if total_value > 0 else 0
            allocation_data.append([
                asset_class,
                str(round(data['value'], 2)),
                str(round(percentage, 2)),
                '0',  # Target percentage
                '0'   # Deviation
            ])
        
        self.enhanced_service._update_sheet_range(f'{sheet_name}!A5:E{len(allocation_data) + 4}', allocation_data)
        
        return {'status': 'success', 'asset_classes': len(allocation_data)}
    
    def _update_history_sheet(self) -> Dict[str, Any]:
        """Update history sheet with trade data."""
        sheet_name = "Portfolio_History"
        
        conn = sqlite3.connect(self.db_path)
        
        try:
            # Get trade history
            history_query = """
                SELECT 
                    t.trade_date,
                    i.symbol,
                    t.trade_type,
                    t.quantity,
                    t.price,
                    t.commission,
                    (t.quantity * t.price + t.commission) as total,
                    '' as pnl
                FROM trades t
                JOIN instruments i ON t.instrument_id = i.instrument_id
                ORDER BY t.trade_date DESC
                LIMIT 100
            """
            
            history_df = pd.read_sql_query(history_query, conn)
            
            history_data = []
            for _, row in history_df.iterrows():
                history_data.append([
                    row['trade_date'],
                    row['symbol'],
                    row['trade_type'],
                    str(round(row['quantity'], 2)),
                    str(round(row['price'], 2)),
                    str(round(row['commission'], 2)),
                    str(round(row['total'], 2)),
                    row['pnl']
                ])
            
            self.enhanced_service._update_sheet_range(f'{sheet_name}!A5:H{len(history_data) + 4}', history_data)
            
            return {'status': 'success', 'trades': len(history_data)}
            
        finally:
            conn.close()
    
    def _apply_portfolio_formatting(self) -> None:
        """Apply formatting to all portfolio sheets."""
        print("🎨 Applying portfolio formatting...")
        
        # Apply formatting to each sheet
        self.formatter.apply_performance_formatting("Portfolio_Positions")
        self.formatter.apply_dashboard_formatting("Portfolio_Overview")
        self.formatter.apply_analysis_formatting("Portfolio_Performance")
        
        # Apply risk-specific formatting
        self.formatter.apply_dashboard_formatting("Portfolio_Risk")
        self.formatter.apply_analysis_formatting("Portfolio_Allocation")
    
    def _create_portfolio_charts(self) -> None:
        """Create charts for portfolio visualization."""
        print("📊 Creating portfolio charts...")
        
        # Create portfolio charts
        self.chart_generator.create_portfolio_chart(self.db_path, "Portfolio_Charts")
    
    def _ensure_sheet_exists(self, sheet_name: str) -> None:
        """Ensure a sheet exists, create if it doesn't."""
        try:
            # Try to get the sheet
            spreadsheet = self.enhanced_service.service.spreadsheets().get(
                spreadsheetId=self.enhanced_service.spreadsheet_id
            ).execute()
            existing_sheets = [sheet['properties']['title'] for sheet in spreadsheet.get('sheets', [])]
            
            if sheet_name not in existing_sheets:
                # Create new sheet
                add_sheet_request = {
                    'addSheet': {
                        'properties': {
                            'title': sheet_name,
                            'gridProperties': {
                                'rowCount': 1000,
                                'columnCount': 20
                            }
                        }
                    }
                }
                
                self.enhanced_service.service.spreadsheets().batchUpdate(
                    spreadsheetId=self.enhanced_service.spreadsheet_id,
                    body={'requests': [add_sheet_request]}
                ).execute()
                
                print(f"✅ Created portfolio sheet: {sheet_name}")
            else:
                # Clear existing sheet
                self.enhanced_service._clear_sheet_range(f'{sheet_name}!A1:Z1000')
                print(f"✅ Cleared existing portfolio sheet: {sheet_name}")
                
        except Exception as e:
            print(f"⚠️ Error managing portfolio sheet {sheet_name}: {e}")
    
    def get_portfolio_summary(self) -> Dict[str, Any]:
        """Get comprehensive portfolio summary."""
        return {
            'positions_count': len(self.positions),
            'total_value': self.metrics.total_value if self.metrics else 0,
            'total_return': self.metrics.total_return if self.metrics else 0,
            'win_rate': self.metrics.win_rate if self.metrics else 0,
            'sheets': list(self.portfolio_sheets.keys()),
            'last_updated': datetime.now().isoformat()
        }

