"""Automated chart generation and visualization for Google Sheets."""

import sqlite3
import pandas as pd
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
from dataclasses import dataclass
from enum import Enum
import json
from .enhanced_google_sheets import EnhancedGoogleSheetsService


class ChartType(Enum):
    """Types of charts that can be generated."""
    LINE = "line"
    COLUMN = "column"
    PIE = "pie"
    SCATTER = "scatter"
    AREA = "area"
    COMBO = "combo"


class ChartPosition(Enum):
    """Chart positioning options."""
    OVERLAY = "overlay"
    EMBED = "embed"


@dataclass
class ChartConfig:
    """Configuration for chart generation."""
    title: str
    chart_type: ChartType
    data_range: str
    x_axis_title: str = ""
    y_axis_title: str = ""
    position: ChartPosition = ChartPosition.EMBED
    width: int = 600
    height: int = 400
    show_legend: bool = True
    show_gridlines: bool = True
    colors: List[str] = None
    custom_options: Dict[str, Any] = None


@dataclass
class ChartData:
    """Data structure for chart information."""
    labels: List[str]
    series: List[Dict[str, Any]]
    summary_stats: Dict[str, Any]


class ChartGenerator:
    """Generate and embed charts in Google Sheets."""
    
    def __init__(self, enhanced_service: EnhancedGoogleSheetsService):
        self.enhanced_service = enhanced_service
        self.service = enhanced_service.service
        self.spreadsheet_id = enhanced_service.spreadsheet_id
        self.charts_created = []
    
    def create_performance_chart(self, db_path: str, sheet_name: str = "Performance") -> Dict[str, Any]:
        """Create a comprehensive performance chart."""
        print("📊 Creating performance chart...")
        
        # Get performance data
        performance_data = self._get_performance_data(db_path)
        
        # Create or update Performance sheet
        self._ensure_sheet_exists(sheet_name)
        
        # Add performance data to sheet
        self._add_performance_data_to_sheet(sheet_name, performance_data)
        
        # Create charts
        charts = []
        
        # P&L over time chart
        pnl_chart = self._create_pnl_chart(sheet_name, performance_data)
        charts.append(pnl_chart)
        
        # Win rate chart
        winrate_chart = self._create_winrate_chart(sheet_name, performance_data)
        charts.append(winrate_chart)
        
        # Asset class distribution
        distribution_chart = self._create_distribution_chart(sheet_name, performance_data)
        charts.append(distribution_chart)
        
        # Monthly performance
        monthly_chart = self._create_monthly_performance_chart(sheet_name, performance_data)
        charts.append(monthly_chart)
        
        return {
            'sheet_name': sheet_name,
            'charts_created': len(charts),
            'charts': charts,
            'status': 'success'
        }
    
    def create_portfolio_chart(self, db_path: str, sheet_name: str = "Portfolio_Charts") -> Dict[str, Any]:
        """Create portfolio visualization charts."""
        print("📈 Creating portfolio charts...")
        
        # Get portfolio data
        portfolio_data = self._get_portfolio_data(db_path)
        
        # Create or update Portfolio_Charts sheet
        self._ensure_sheet_exists(sheet_name)
        
        # Add portfolio data to sheet
        self._add_portfolio_data_to_sheet(sheet_name, portfolio_data)
        
        # Create charts
        charts = []
        
        # Portfolio allocation pie chart
        allocation_chart = self._create_allocation_chart(sheet_name, portfolio_data)
        charts.append(allocation_chart)
        
        # Position sizes chart
        sizes_chart = self._create_position_sizes_chart(sheet_name, portfolio_data)
        charts.append(sizes_chart)
        
        # Risk distribution
        risk_chart = self._create_risk_distribution_chart(sheet_name, portfolio_data)
        charts.append(risk_chart)
        
        return {
            'sheet_name': sheet_name,
            'charts_created': len(charts),
            'charts': charts,
            'status': 'success'
        }
    
    def create_analytics_chart(self, db_path: str, sheet_name: str = "Analytics") -> Dict[str, Any]:
        """Create advanced analytics charts."""
        print("📊 Creating analytics charts...")
        
        # Get analytics data
        analytics_data = self._get_analytics_data(db_path)
        
        # Create or update Analytics sheet
        self._ensure_sheet_exists(sheet_name)
        
        # Add analytics data to sheet
        self._add_analytics_data_to_sheet(sheet_name, analytics_data)
        
        # Create charts
        charts = []
        
        # Trade frequency chart
        frequency_chart = self._create_frequency_chart(sheet_name, analytics_data)
        charts.append(frequency_chart)
        
        # Time of day analysis
        time_chart = self._create_time_analysis_chart(sheet_name, analytics_data)
        charts.append(time_chart)
        
        # Strategy performance
        strategy_chart = self._create_strategy_performance_chart(sheet_name, analytics_data)
        charts.append(strategy_chart)
        
        return {
            'sheet_name': sheet_name,
            'charts_created': len(charts),
            'charts': charts,
            'status': 'success'
        }
    
    def _get_performance_data(self, db_path: str) -> ChartData:
        """Get performance data from database."""
        conn = sqlite3.connect(db_path)
        
        try:
            # Daily P&L
            daily_pnl_query = """
                SELECT 
                    DATE(trade_date) as date,
                    SUM(CASE 
                        WHEN trade_type = 'SELL' THEN (t.price * t.quantity) - t.commission
                        WHEN trade_type = 'BUY' THEN -(t.price * t.quantity) - t.commission
                        ELSE 0 
                    END) as daily_pnl
                FROM trades t
                GROUP BY DATE(trade_date)
                ORDER BY date
            """
            daily_pnl_df = pd.read_sql_query(daily_pnl_query, conn)
            
            # Win rate by asset class
            winrate_query = """
                SELECT 
                    i.asset_class,
                    COUNT(*) as total_trades,
                    SUM(CASE WHEN t.trade_type = 'SELL' THEN 1 ELSE 0 END) as sell_trades,
                    AVG(CASE 
                        WHEN t.trade_type = 'SELL' THEN (t.price * t.quantity) - t.commission
                        ELSE 0 
                    END) as avg_pnl
                FROM trades t
                JOIN instruments i ON t.instrument_id = i.instrument_id
                GROUP BY i.asset_class
            """
            winrate_df = pd.read_sql_query(winrate_query, conn)
            
            # Asset class distribution
            distribution_query = """
                SELECT 
                    i.asset_class,
                    COUNT(*) as trade_count,
                    SUM(t.quantity * t.price) as total_value
                FROM trades t
                JOIN instruments i ON t.instrument_id = i.instrument_id
                GROUP BY i.asset_class
            """
            distribution_df = pd.read_sql_query(distribution_query, conn)
            
            # Monthly performance
            monthly_query = """
                SELECT 
                    strftime('%Y-%m', trade_date) as month,
                    SUM(CASE 
                        WHEN trade_type = 'SELL' THEN (t.price * t.quantity) - t.commission
                        WHEN trade_type = 'BUY' THEN -(t.price * t.quantity) - t.commission
                        ELSE 0 
                    END) as monthly_pnl,
                    COUNT(*) as trade_count
                FROM trades t
                GROUP BY strftime('%Y-%m', trade_date)
                ORDER BY month
            """
            monthly_df = pd.read_sql_query(monthly_query, conn)
            
            return ChartData(
                labels=list(daily_pnl_df['date']),
                series=[
                    {
                        'name': 'Daily P&L',
                        'data': daily_pnl_df['daily_pnl'].tolist(),
                        'type': 'line'
                    }
                ],
                summary_stats={
                    'daily_pnl': daily_pnl_df,
                    'winrate': winrate_df,
                    'distribution': distribution_df,
                    'monthly': monthly_df
                }
            )
            
        finally:
            conn.close()
    
    def _get_portfolio_data(self, db_path: str) -> ChartData:
        """Get portfolio data from database."""
        conn = sqlite3.connect(db_path)
        
        try:
            # Current positions
            positions_query = """
                SELECT 
                    i.symbol,
                    i.asset_class,
                    SUM(CASE 
                        WHEN t.trade_type = 'BUY' THEN t.quantity
                        WHEN t.trade_type = 'SELL' THEN -t.quantity
                        ELSE 0 
                    END) as current_position,
                    AVG(CASE 
                        WHEN t.trade_type = 'BUY' THEN t.price
                        ELSE NULL 
                    END) as avg_buy_price,
                    COUNT(*) as trade_count
                FROM trades t
                JOIN instruments i ON t.instrument_id = i.instrument_id
                GROUP BY i.symbol, i.asset_class
                HAVING current_position != 0
                ORDER BY ABS(current_position) DESC
            """
            positions_df = pd.read_sql_query(positions_query, conn)
            
            # Asset allocation
            allocation_query = """
                SELECT 
                    i.asset_class,
                    COUNT(DISTINCT i.symbol) as unique_symbols,
                    SUM(ABS(t.quantity * t.price)) as total_value
                FROM trades t
                JOIN instruments i ON t.instrument_id = i.instrument_id
                GROUP BY i.asset_class
            """
            allocation_df = pd.read_sql_query(allocation_query, conn)
            
            return ChartData(
                labels=positions_df['symbol'].tolist(),
                series=[
                    {
                        'name': 'Position Size',
                        'data': positions_df['current_position'].tolist(),
                        'type': 'column'
                    }
                ],
                summary_stats={
                    'positions': positions_df,
                    'allocation': allocation_df
                }
            )
            
        finally:
            conn.close()
    
    def _get_analytics_data(self, db_path: str) -> ChartData:
        """Get analytics data from database."""
        conn = sqlite3.connect(db_path)
        
        try:
            # Trade frequency by day of week
            frequency_query = """
                SELECT 
                    CASE strftime('%w', trade_date)
                        WHEN '0' THEN 'Sunday'
                        WHEN '1' THEN 'Monday'
                        WHEN '2' THEN 'Tuesday'
                        WHEN '3' THEN 'Wednesday'
                        WHEN '4' THEN 'Thursday'
                        WHEN '5' THEN 'Friday'
                        WHEN '6' THEN 'Saturday'
                    END as day_of_week,
                    COUNT(*) as trade_count
                FROM trades
                GROUP BY strftime('%w', trade_date)
                ORDER BY strftime('%w', trade_date)
            """
            frequency_df = pd.read_sql_query(frequency_query, conn)
            
            # Time analysis (if we had time data)
            time_query = """
                SELECT 
                    strftime('%H', trade_date) as hour,
                    COUNT(*) as trade_count
                FROM trades
                WHERE strftime('%H', trade_date) IS NOT NULL
                GROUP BY strftime('%H', trade_date)
                ORDER BY hour
            """
            time_df = pd.read_sql_query(time_query, conn)
            
            return ChartData(
                labels=frequency_df['day_of_week'].tolist(),
                series=[
                    {
                        'name': 'Trade Count',
                        'data': frequency_df['trade_count'].tolist(),
                        'type': 'column'
                    }
                ],
                summary_stats={
                    'frequency': frequency_df,
                    'time': time_df
                }
            )
            
        finally:
            conn.close()
    
    def _ensure_sheet_exists(self, sheet_name: str) -> None:
        """Ensure a sheet exists, create if it doesn't."""
        try:
            # Try to get the sheet
            spreadsheet = self.service.spreadsheets().get(spreadsheetId=self.spreadsheet_id).execute()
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
                
                self.service.spreadsheets().batchUpdate(
                    spreadsheetId=self.spreadsheet_id,
                    body={'requests': [add_sheet_request]}
                ).execute()
                
                print(f"✅ Created new sheet: {sheet_name}")
            else:
                # Clear existing sheet
                self.enhanced_service._clear_sheet_range(f'{sheet_name}!A1:Z1000')
                print(f"✅ Cleared existing sheet: {sheet_name}")
                
        except Exception as e:
            print(f"⚠️ Error managing sheet {sheet_name}: {e}")
    
    def _add_performance_data_to_sheet(self, sheet_name: str, data: ChartData) -> None:
        """Add performance data to sheet."""
        try:
            # Add headers
            headers = [
                ['Performance Dashboard'],
                ['Generated: ' + datetime.now().strftime('%Y-%m-%d %H:%M:%S')],
                [''],
                ['Daily P&L'],
                ['Date', 'P&L', 'Cumulative P&L']
            ]
            
            # Add daily P&L data
            daily_data = data.summary_stats['daily_pnl']
            cumulative_pnl = daily_data['daily_pnl'].cumsum()
            
            performance_rows = []
            for _, row in daily_data.iterrows():
                performance_rows.append([
                    row['date'],
                    row['daily_pnl'],
                    cumulative_pnl[row.name]
                ])
            
            # Add win rate data
            headers.extend([
                [''],
                ['Win Rate by Asset Class'],
                ['Asset Class', 'Total Trades', 'Sell Trades', 'Win Rate %', 'Avg P&L']
            ])
            
            winrate_rows = []
            for _, row in data.summary_stats['winrate'].iterrows():
                win_rate = (row['sell_trades'] / row['total_trades'] * 100) if row['total_trades'] > 0 else 0
                winrate_rows.append([
                    row['asset_class'],
                    row['total_trades'],
                    row['sell_trades'],
                    round(win_rate, 2),
                    round(row['avg_pnl'], 2)
                ])
            
            # Combine all data
            all_rows = headers + performance_rows + [['']] + [
                ['Asset Class Distribution'],
                ['Asset Class', 'Trade Count', 'Total Value']
            ] + [
                [row['asset_class'], row['trade_count'], row['total_value']]
                for _, row in data.summary_stats['distribution'].iterrows()
            ]
            
            # Update sheet
            self.enhanced_service._update_sheet_range(f'{sheet_name}!A1:C{len(all_rows)}', all_rows)
            
        except Exception as e:
            print(f"⚠️ Error adding performance data: {e}")
    
    def _add_portfolio_data_to_sheet(self, sheet_name: str, data: ChartData) -> None:
        """Add portfolio data to sheet."""
        try:
            headers = [
                ['Portfolio Dashboard'],
                ['Generated: ' + datetime.now().strftime('%Y-%m-%d %H:%M:%S')],
                [''],
                ['Current Positions'],
                ['Symbol', 'Asset Class', 'Position', 'Avg Price', 'Trade Count']
            ]
            
            position_rows = []
            for _, row in data.summary_stats['positions'].iterrows():
                position_rows.append([
                    row['symbol'],
                    row['asset_class'],
                    row['current_position'],
                    round(row['avg_buy_price'], 2) if pd.notna(row['avg_buy_price']) else '',
                    row['trade_count']
                ])
            
            # Add allocation data
            headers.extend([
                [''],
                ['Asset Allocation'],
                ['Asset Class', 'Unique Symbols', 'Total Value']
            ])
            
            allocation_rows = []
            for _, row in data.summary_stats['allocation'].iterrows():
                allocation_rows.append([
                    row['asset_class'],
                    row['unique_symbols'],
                    round(row['total_value'], 2)
                ])
            
            all_rows = headers + position_rows + [['']] + [
                ['Asset Allocation'],
                ['Asset Class', 'Unique Symbols', 'Total Value']
            ] + allocation_rows
            
            self.enhanced_service._update_sheet_range(f'{sheet_name}!A1:C{len(all_rows)}', all_rows)
            
        except Exception as e:
            print(f"⚠️ Error adding portfolio data: {e}")
    
    def _add_analytics_data_to_sheet(self, sheet_name: str, data: ChartData) -> None:
        """Add analytics data to sheet."""
        try:
            headers = [
                ['Analytics Dashboard'],
                ['Generated: ' + datetime.now().strftime('%Y-%m-%d %H:%M:%S')],
                [''],
                ['Trade Frequency by Day'],
                ['Day of Week', 'Trade Count']
            ]
            
            frequency_rows = []
            for _, row in data.summary_stats['frequency'].iterrows():
                frequency_rows.append([
                    row['day_of_week'],
                    row['trade_count']
                ])
            
            all_rows = headers + frequency_rows
            
            self.enhanced_service._update_sheet_range(f'{sheet_name}!A1:B{len(all_rows)}', all_rows)
            
        except Exception as e:
            print(f"⚠️ Error adding analytics data: {e}")
    
    def _create_pnl_chart(self, sheet_name: str, data: ChartData) -> Dict[str, Any]:
        """Create P&L over time chart."""
        chart_config = {
            'title': 'Daily P&L Over Time',
            'chartType': 'LINE',
            'dataRange': f'{sheet_name}!A5:C{len(data.labels) + 5}',
            'position': {
                'sheetId': self.enhanced_service._get_sheet_id(sheet_name),
                'startRowIndex': 0,
                'endRowIndex': 20,
                'startColumnIndex': 5,
                'endColumnIndex': 11
            }
        }
        
        return self._create_chart(chart_config)
    
    def _create_winrate_chart(self, sheet_name: str, data: ChartData) -> Dict[str, Any]:
        """Create win rate chart."""
        chart_config = {
            'title': 'Win Rate by Asset Class',
            'chartType': 'COLUMN',
            'dataRange': f'{sheet_name}!A8:E{len(data.summary_stats["winrate"]) + 8}',
            'position': {
                'sheetId': self.enhanced_service._get_sheet_id(sheet_name),
                'startRowIndex': 0,
                'endRowIndex': 20,
                'startColumnIndex': 12,
                'endColumnIndex': 18
            }
        }
        
        return self._create_chart(chart_config)
    
    def _create_distribution_chart(self, sheet_name: str, data: ChartData) -> Dict[str, Any]:
        """Create asset class distribution chart."""
        chart_config = {
            'title': 'Asset Class Distribution',
            'chartType': 'PIE',
            'dataRange': f'{sheet_name}!A{len(data.summary_stats["daily_pnl"]) + 10}:C{len(data.summary_stats["daily_pnl"]) + len(data.summary_stats["distribution"]) + 10}',
            'position': {
                'sheetId': self.enhanced_service._get_sheet_id(sheet_name),
                'startRowIndex': 25,
                'endRowIndex': 45,
                'startColumnIndex': 5,
                'endColumnIndex': 11
            }
        }
        
        return self._create_chart(chart_config)
    
    def _create_monthly_performance_chart(self, sheet_name: str, data: ChartData) -> Dict[str, Any]:
        """Create monthly performance chart."""
        chart_config = {
            'title': 'Monthly Performance',
            'chartType': 'COMBO',
            'dataRange': f'{sheet_name}!A{len(data.summary_stats["daily_pnl"]) + 15}:D{len(data.summary_stats["daily_pnl"]) + len(data.summary_stats["monthly"]) + 15}',
            'position': {
                'sheetId': self.enhanced_service._get_sheet_id(sheet_name),
                'startRowIndex': 25,
                'endRowIndex': 45,
                'startColumnIndex': 12,
                'endColumnIndex': 18
            }
        }
        
        return self._create_chart(chart_config)
    
    def _create_allocation_chart(self, sheet_name: str, data: ChartData) -> Dict[str, Any]:
        """Create portfolio allocation chart."""
        chart_config = {
            'title': 'Portfolio Allocation',
            'chartType': 'PIE',
            'dataRange': f'{sheet_name}!A{len(data.summary_stats["positions"]) + 8}:C{len(data.summary_stats["positions"]) + len(data.summary_stats["allocation"]) + 8}',
            'position': {
                'sheetId': self.enhanced_service._get_sheet_id(sheet_name),
                'startRowIndex': 0,
                'endRowIndex': 20,
                'startColumnIndex': 8,
                'endColumnIndex': 14
            }
        }
        
        return self._create_chart(chart_config)
    
    def _create_position_sizes_chart(self, sheet_name: str, data: ChartData) -> Dict[str, Any]:
        """Create position sizes chart."""
        chart_config = {
            'title': 'Position Sizes',
            'chartType': 'COLUMN',
            'dataRange': f'{sheet_name}!A5:C{len(data.summary_stats["positions"]) + 5}',
            'position': {
                'sheetId': self.enhanced_service._get_sheet_id(sheet_name),
                'startRowIndex': 0,
                'endRowIndex': 20,
                'startColumnIndex': 2,
                'endColumnIndex': 8
            }
        }
        
        return self._create_chart(chart_config)
    
    def _create_risk_distribution_chart(self, sheet_name: str, data: ChartData) -> Dict[str, Any]:
        """Create risk distribution chart."""
        chart_config = {
            'title': 'Risk Distribution',
            'chartType': 'AREA',
            'dataRange': f'{sheet_name}!A5:E{len(data.summary_stats["positions"]) + 5}',
            'position': {
                'sheetId': self.enhanced_service._get_sheet_id(sheet_name),
                'startRowIndex': 25,
                'endRowIndex': 45,
                'startColumnIndex': 2,
                'endColumnIndex': 8
            }
        }
        
        return self._create_chart(chart_config)
    
    def _create_frequency_chart(self, sheet_name: str, data: ChartData) -> Dict[str, Any]:
        """Create trade frequency chart."""
        chart_config = {
            'title': 'Trade Frequency by Day of Week',
            'chartType': 'COLUMN',
            'dataRange': f'{sheet_name}!A5:B{len(data.summary_stats["frequency"]) + 5}',
            'position': {
                'sheetId': self.enhanced_service._get_sheet_id(sheet_name),
                'startRowIndex': 0,
                'endRowIndex': 20,
                'startColumnIndex': 4,
                'endColumnIndex': 10
            }
        }
        
        return self._create_chart(chart_config)
    
    def _create_time_analysis_chart(self, sheet_name: str, data: ChartData) -> Dict[str, Any]:
        """Create time analysis chart."""
        chart_config = {
            'title': 'Trade Frequency by Hour',
            'chartType': 'LINE',
            'dataRange': f'{sheet_name}!A{len(data.summary_stats["frequency"]) + 8}:B{len(data.summary_stats["frequency"]) + len(data.summary_stats["time"]) + 8}',
            'position': {
                'sheetId': self.enhanced_service._get_sheet_id(sheet_name),
                'startRowIndex': 0,
                'endRowIndex': 20,
                'startColumnIndex': 12,
                'endColumnIndex': 18
            }
        }
        
        return self._create_chart(chart_config)
    
    def _create_strategy_performance_chart(self, sheet_name: str, data: ChartData) -> Dict[str, Any]:
        """Create strategy performance chart."""
        chart_config = {
            'title': 'Strategy Performance',
            'chartType': 'COMBO',
            'dataRange': f'{sheet_name}!A{len(data.summary_stats["frequency"]) + len(data.summary_stats["time"]) + 12}:D{len(data.summary_stats["frequency"]) + len(data.summary_stats["time"]) + 15}',
            'position': {
                'sheetId': self.enhanced_service._get_sheet_id(sheet_name),
                'startRowIndex': 25,
                'endRowIndex': 45,
                'startColumnIndex': 4,
                'endColumnIndex': 10
            }
        }
        
        return self._create_chart(chart_config)
    
    def _create_chart(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Create a chart using Google Sheets API."""
        try:
            chart_request = {
                'addChart': {
                    'chart': {
                        'spec': {
                            'title': config['title'],
                            'basicChart': {
                                'chartType': config['chartType'],
                                'legendPosition': 'BOTTOM_LEGEND',
                                'axis': [
                                    {
                                        'position': 'BOTTOM_AXIS',
                                        'title': 'X Axis'
                                    },
                                    {
                                        'position': 'LEFT_AXIS',
                                        'title': 'Y Axis'
                                    }
                                ],
                                'domains': [
                                    {
                                        'domain': {
                                            'sourceRange': {
                                                'sources': [
                                                    {
                                                        'sheetId': self.enhanced_service._get_sheet_id(config['dataRange'].split('!')[0]),
                                                        'startRowIndex': 0,
                                                        'endRowIndex': 100,
                                                        'startColumnIndex': 0,
                                                        'endColumnIndex': 1
                                                    }
                                                ]
                                            }
                                        }
                                    }
                                ],
                                'series': [
                                    {
                                        'series': {
                                            'sourceRange': {
                                                'sources': [
                                                    {
                                                        'sheetId': self.enhanced_service._get_sheet_id(config['dataRange'].split('!')[0]),
                                                        'startRowIndex': 0,
                                                        'endRowIndex': 100,
                                                        'startColumnIndex': 1,
                                                        'endColumnIndex': 2
                                                    }
                                                ]
                                            }
                                        }
                                    }
                                ]
                            }
                        },
                        'position': config['position']
                    }
                }
            }
            
            response = self.service.spreadsheets().batchUpdate(
                spreadsheetId=self.spreadsheet_id,
                body={'requests': [chart_request]}
            ).execute()
            
            chart_id = response['replies'][0]['addChart']['chart']['chartId']
            self.charts_created.append(chart_id)
            
            return {
                'chart_id': chart_id,
                'title': config['title'],
                'type': config['chartType'],
                'status': 'success'
            }
            
        except Exception as e:
            print(f"⚠️ Error creating chart: {e}")
            return {
                'title': config['title'],
                'type': config['chartType'],
                'status': 'error',
                'error': str(e)
            }
    
    def get_charts_summary(self) -> Dict[str, Any]:
        """Get summary of created charts."""
        return {
            'total_charts': len(self.charts_created),
            'chart_ids': self.charts_created,
            'status': 'success'
        }

