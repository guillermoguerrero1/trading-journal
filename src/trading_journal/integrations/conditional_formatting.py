"""Conditional formatting for performance tracking in Google Sheets."""

import sqlite3
import pandas as pd
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
from dataclasses import dataclass
from enum import Enum
from .enhanced_google_sheets import EnhancedGoogleSheetsService


class FormatType(Enum):
    """Types of conditional formatting."""
    COLOR_SCALE = "colorScale"
    DATA_BAR = "dataBar"
    ICON_SET = "iconSet"
    CONDITIONAL = "conditional"


class ComparisonType(Enum):
    """Comparison types for conditional formatting."""
    EQUAL = "EQUAL"
    NOT_EQUAL = "NOT_EQUAL"
    GREATER_THAN = "GREATER_THAN"
    LESS_THAN = "LESS_THAN"
    GREATER_THAN_OR_EQUAL = "GREATER_THAN_OR_EQUAL"
    LESS_THAN_OR_EQUAL = "LESS_THAN_OR_EQUAL"


@dataclass
class FormatRule:
    """A conditional formatting rule."""
    name: str
    range: str
    format_type: FormatType
    condition: Dict[str, Any]
    style: Dict[str, Any]
    enabled: bool = True


@dataclass
class ColorScale:
    """Color scale configuration."""
    min_color: str = "#ff0000"  # Red
    mid_color: str = "#ffff00"  # Yellow
    max_color: str = "#00ff00"  # Green
    min_value: Optional[float] = None
    max_value: Optional[float] = None


@dataclass
class DataBar:
    """Data bar configuration."""
    color: str = "#4285f4"  # Blue
    show_value: bool = True


class ConditionalFormatter:
    """Apply conditional formatting to Google Sheets for performance tracking."""
    
    def __init__(self, enhanced_service: EnhancedGoogleSheetsService):
        self.enhanced_service = enhanced_service
        self.service = enhanced_service.service
        self.spreadsheet_id = enhanced_service.spreadsheet_id
        self.formatting_rules = []
    
    def apply_performance_formatting(self, sheet_name: str = "Trades") -> Dict[str, Any]:
        """Apply comprehensive performance formatting to trades sheet."""
        print(f"🎨 Applying performance formatting to {sheet_name}...")
        
        sheet_id = self.enhanced_service._get_sheet_id(sheet_name)
        requests = []
        
        # P&L formatting (if we have a P&L column)
        requests.extend(self._create_pnl_formatting(sheet_id, sheet_name))
        
        # Trade type formatting
        requests.extend(self._create_trade_type_formatting(sheet_id))
        
        # Price formatting
        requests.extend(self._create_price_formatting(sheet_id))
        
        # Quantity formatting
        requests.extend(self._create_quantity_formatting(sheet_id))
        
        # Date formatting
        requests.extend(self._create_date_formatting(sheet_id))
        
        # Asset class formatting
        requests.extend(self._create_asset_class_formatting(sheet_id))
        
        # Commission formatting
        requests.extend(self._create_commission_formatting(sheet_id))
        
        # Apply all formatting rules
        if requests:
            self.service.spreadsheets().batchUpdate(
                spreadsheetId=self.spreadsheet_id,
                body={'requests': requests}
            ).execute()
            
            print(f"✅ Applied {len(requests)} formatting rules to {sheet_name}")
            
            return {
                'sheet_name': sheet_name,
                'rules_applied': len(requests),
                'status': 'success'
            }
        else:
            return {
                'sheet_name': sheet_name,
                'rules_applied': 0,
                'status': 'no_rules'
            }
    
    def apply_dashboard_formatting(self, sheet_name: str = "Dashboard") -> Dict[str, Any]:
        """Apply formatting to dashboard sheet."""
        print(f"📊 Applying dashboard formatting to {sheet_name}...")
        
        sheet_id = self.enhanced_service._get_sheet_id(sheet_name)
        requests = []
        
        # Performance metrics formatting
        requests.extend(self._create_performance_metrics_formatting(sheet_id))
        
        # Position formatting
        requests.extend(self._create_position_formatting(sheet_id))
        
        # Risk metrics formatting
        requests.extend(self._create_risk_metrics_formatting(sheet_id))
        
        # Apply formatting
        if requests:
            self.service.spreadsheets().batchUpdate(
                spreadsheetId=self.spreadsheet_id,
                body={'requests': requests}
            ).execute()
            
            print(f"✅ Applied {len(requests)} dashboard formatting rules")
            
            return {
                'sheet_name': sheet_name,
                'rules_applied': len(requests),
                'status': 'success'
            }
        
        return {
            'sheet_name': sheet_name,
            'rules_applied': 0,
            'status': 'no_rules'
        }
    
    def apply_analysis_formatting(self, sheet_name: str = "Analysis") -> Dict[str, Any]:
        """Apply formatting to analysis sheet."""
        print(f"📈 Applying analysis formatting to {sheet_name}...")
        
        sheet_id = self.enhanced_service._get_sheet_id(sheet_name)
        requests = []
        
        # Win rate formatting
        requests.extend(self._create_winrate_formatting(sheet_id))
        
        # Performance indicators
        requests.extend(self._create_performance_indicators_formatting(sheet_id))
        
        # Statistical formatting
        requests.extend(self._create_statistical_formatting(sheet_id))
        
        # Apply formatting
        if requests:
            self.service.spreadsheets().batchUpdate(
                spreadsheetId=self.spreadsheet_id,
                body={'requests': requests}
            ).execute()
            
            print(f"✅ Applied {len(requests)} analysis formatting rules")
            
            return {
                'sheet_name': sheet_name,
                'rules_applied': len(requests),
                'status': 'success'
            }
        
        return {
            'sheet_name': sheet_name,
            'rules_applied': 0,
            'status': 'no_rules'
        }
    
    def _create_pnl_formatting(self, sheet_id: int, sheet_name: str) -> List[Dict[str, Any]]:
        """Create P&L conditional formatting rules."""
        requests = []
        
        # If we have a P&L column (assuming column M for now)
        # Green for positive P&L, red for negative
        requests.append({
            'addConditionalFormatRule': {
                'rule': {
                    'ranges': [{
                        'sheetId': sheet_id,
                        'startRowIndex': 1,  # Skip header
                        'endRowIndex': 1000,
                        'startColumnIndex': 12,  # Column M (P&L)
                        'endColumnIndex': 13
                    }],
                    'booleanRule': {
                        'condition': {
                            'type': 'NUMBER_GREATER_THAN_OR_EQUAL',
                            'values': [{'userEnteredValue': '0.01'}]
                        },
                        'format': {
                            'backgroundColor': {'red': 0.8, 'green': 1.0, 'blue': 0.8},
                            'textFormat': {
                                'foregroundColor': {'red': 0.0, 'green': 0.5, 'blue': 0.0},
                                'bold': True
                            }
                        }
                    }
                },
                'index': 0
            }
        })
        
        requests.append({
            'addConditionalFormatRule': {
                'rule': {
                    'ranges': [{
                        'sheetId': sheet_id,
                        'startRowIndex': 1,
                        'endRowIndex': 1000,
                        'startColumnIndex': 12,
                        'endColumnIndex': 13
                    }],
                    'booleanRule': {
                        'condition': {
                            'type': 'NUMBER_LESS_THAN_OR_EQUAL',
                            'values': [{'userEnteredValue': '-0.01'}]
                        },
                        'format': {
                            'backgroundColor': {'red': 1.0, 'green': 0.8, 'blue': 0.8},
                            'textFormat': {
                                'foregroundColor': {'red': 0.7, 'green': 0.0, 'blue': 0.0},
                                'bold': True
                            }
                        }
                    }
                },
                'index': 1
            }
        })
        
        return requests
    
    def _create_trade_type_formatting(self, sheet_id: int) -> List[Dict[str, Any]]:
        """Create trade type formatting rules."""
        requests = []
        
        # BUY trades - blue background
        requests.append({
            'addConditionalFormatRule': {
                'rule': {
                    'ranges': [{
                        'sheetId': sheet_id,
                        'startRowIndex': 1,
                        'endRowIndex': 1000,
                        'startColumnIndex': 4,  # Trade Type column
                        'endColumnIndex': 5
                    }],
                    'booleanRule': {
                        'condition': {
                            'type': 'TEXT_CONTAINS',
                            'values': [{'userEnteredValue': 'BUY'}]
                        },
                        'format': {
                            'backgroundColor': {'red': 0.8, 'green': 0.9, 'blue': 1.0},
                            'textFormat': {
                                'foregroundColor': {'red': 0.0, 'green': 0.0, 'blue': 0.8},
                                'bold': True
                            }
                        }
                    }
                },
                'index': 0
            }
        })
        
        # SELL trades - orange background
        requests.append({
            'addConditionalFormatRule': {
                'rule': {
                    'ranges': [{
                        'sheetId': sheet_id,
                        'startRowIndex': 1,
                        'endRowIndex': 1000,
                        'startColumnIndex': 4,
                        'endColumnIndex': 5
                    }],
                    'booleanRule': {
                        'condition': {
                            'type': 'TEXT_CONTAINS',
                            'values': [{'userEnteredValue': 'SELL'}]
                        },
                        'format': {
                            'backgroundColor': {'red': 1.0, 'green': 0.9, 'blue': 0.8},
                            'textFormat': {
                                'foregroundColor': {'red': 0.8, 'green': 0.4, 'blue': 0.0},
                                'bold': True
                            }
                        }
                    }
                },
                'index': 1
            }
        })
        
        return requests
    
    def _create_price_formatting(self, sheet_id: int) -> List[Dict[str, Any]]:
        """Create price formatting rules."""
        requests = []
        
        # Price color scale - green for high prices, red for low prices
        requests.append({
            'addConditionalFormatRule': {
                'rule': {
                    'ranges': [{
                        'sheetId': sheet_id,
                        'startRowIndex': 1,
                        'endRowIndex': 1000,
                        'startColumnIndex': 6,  # Price column
                        'endColumnIndex': 7
                    }],
                    'gradientRule': {
                        'minpoint': {
                            'color': {'red': 1.0, 'green': 0.8, 'blue': 0.8},
                            'type': 'MIN'
                        },
                        'maxpoint': {
                            'color': {'red': 0.8, 'green': 1.0, 'blue': 0.8},
                            'type': 'MAX'
                        }
                    }
                },
                'index': 0
            }
        })
        
        return requests
    
    def _create_quantity_formatting(self, sheet_id: int) -> List[Dict[str, Any]]:
        """Create quantity formatting rules."""
        requests = []
        
        # Large quantities - bold
        requests.append({
            'addConditionalFormatRule': {
                'rule': {
                    'ranges': [{
                        'sheetId': sheet_id,
                        'startRowIndex': 1,
                        'endRowIndex': 1000,
                        'startColumnIndex': 5,  # Quantity column
                        'endColumnIndex': 6
                    }],
                    'booleanRule': {
                        'condition': {
                            'type': 'NUMBER_GREATER_THAN_OR_EQUAL',
                            'values': [{'userEnteredValue': '100'}]
                        },
                        'format': {
                            'textFormat': {
                                'bold': True,
                                'foregroundColor': {'red': 0.0, 'green': 0.0, 'blue': 0.8}
                            }
                        }
                    }
                },
                'index': 0
            }
        })
        
        return requests
    
    def _create_date_formatting(self, sheet_id: int) -> List[Dict[str, Any]]:
        """Create date formatting rules."""
        requests = []
        
        # Recent dates - highlight
        requests.append({
            'addConditionalFormatRule': {
                'rule': {
                    'ranges': [{
                        'sheetId': sheet_id,
                        'startRowIndex': 1,
                        'endRowIndex': 1000,
                        'startColumnIndex': 0,  # Date column
                        'endColumnIndex': 1
                    }],
                    'booleanRule': {
                        'condition': {
                            'type': 'DATE_AFTER',
                            'values': [{'relativeDate': 'TODAY', 'offset': -7}]
                        },
                        'format': {
                            'backgroundColor': {'red': 1.0, 'green': 1.0, 'blue': 0.8},
                            'textFormat': {
                                'bold': True
                            }
                        }
                    }
                },
                'index': 0
            }
        })
        
        return requests
    
    def _create_asset_class_formatting(self, sheet_id: int) -> List[Dict[str, Any]]:
        """Create asset class formatting rules."""
        requests = []
        
        # Different colors for each asset class
        asset_classes = [
            {'name': 'Stock', 'color': {'red': 0.8, 'green': 0.8, 'blue': 1.0}},
            {'name': 'Futures', 'color': {'red': 1.0, 'green': 0.8, 'blue': 0.8}},
            {'name': 'Options', 'color': {'red': 0.8, 'green': 1.0, 'blue': 0.8}},
            {'name': 'ETF', 'color': {'red': 1.0, 'green': 1.0, 'blue': 0.8}}
        ]
        
        for i, asset_class in enumerate(asset_classes):
            requests.append({
                'addConditionalFormatRule': {
                    'rule': {
                        'ranges': [{
                            'sheetId': sheet_id,
                            'startRowIndex': 1,
                            'endRowIndex': 1000,
                            'startColumnIndex': 3,  # Asset Class column
                            'endColumnIndex': 4
                        }],
                        'booleanRule': {
                            'condition': {
                                'type': 'TEXT_CONTAINS',
                                'values': [{'userEnteredValue': asset_class['name']}]
                            },
                            'format': {
                                'backgroundColor': asset_class['color'],
                                'textFormat': {
                                    'bold': True
                                }
                            }
                        }
                    },
                    'index': i
                }
            })
        
        return requests
    
    def _create_commission_formatting(self, sheet_id: int) -> List[Dict[str, Any]]:
        """Create commission formatting rules."""
        requests = []
        
        # High commission - red background
        requests.append({
            'addConditionalFormatRule': {
                'rule': {
                    'ranges': [{
                        'sheetId': sheet_id,
                        'startRowIndex': 1,
                        'endRowIndex': 1000,
                        'startColumnIndex': 7,  # Commission column
                        'endColumnIndex': 8
                    }],
                    'booleanRule': {
                        'condition': {
                            'type': 'NUMBER_GREATER_THAN_OR_EQUAL',
                            'values': [{'userEnteredValue': '10'}]
                        },
                        'format': {
                            'backgroundColor': {'red': 1.0, 'green': 0.8, 'blue': 0.8},
                            'textFormat': {
                                'bold': True,
                                'foregroundColor': {'red': 0.7, 'green': 0.0, 'blue': 0.0}
                            }
                        }
                    }
                },
                'index': 0
            }
        })
        
        return requests
    
    def _create_performance_metrics_formatting(self, sheet_id: int) -> List[Dict[str, Any]]:
        """Create performance metrics formatting for dashboard."""
        requests = []
        
        # Win rate color scale
        requests.append({
            'addConditionalFormatRule': {
                'rule': {
                    'ranges': [{
                        'sheetId': sheet_id,
                        'startRowIndex': 0,
                        'endRowIndex': 100,
                        'startColumnIndex': 1,
                        'endColumnIndex': 2
                    }],
                    'gradientRule': {
                        'minpoint': {
                            'color': {'red': 1.0, 'green': 0.8, 'blue': 0.8},
                            'type': 'MIN'
                        },
                        'midpoint': {
                            'color': {'red': 1.0, 'green': 1.0, 'blue': 0.8},
                            'type': 'PERCENTILE',
                            'value': '50'
                        },
                        'maxpoint': {
                            'color': {'red': 0.8, 'green': 1.0, 'blue': 0.8},
                            'type': 'MAX'
                        }
                    }
                },
                'index': 0
            }
        })
        
        return requests
    
    def _create_position_formatting(self, sheet_id: int) -> List[Dict[str, Any]]:
        """Create position formatting for dashboard."""
        requests = []
        
        # Long positions - green
        requests.append({
            'addConditionalFormatRule': {
                'rule': {
                    'ranges': [{
                        'sheetId': sheet_id,
                        'startRowIndex': 0,
                        'endRowIndex': 100,
                        'startColumnIndex': 3,
                        'endColumnIndex': 4
                    }],
                    'booleanRule': {
                        'condition': {
                            'type': 'NUMBER_GREATER_THAN_OR_EQUAL',
                            'values': [{'userEnteredValue': '0.01'}]
                        },
                        'format': {
                            'backgroundColor': {'red': 0.8, 'green': 1.0, 'blue': 0.8},
                            'textFormat': {
                                'bold': True,
                                'foregroundColor': {'red': 0.0, 'green': 0.5, 'blue': 0.0}
                            }
                        }
                    }
                },
                'index': 0
            }
        })
        
        # Short positions - red
        requests.append({
            'addConditionalFormatRule': {
                'rule': {
                    'ranges': [{
                        'sheetId': sheet_id,
                        'startRowIndex': 0,
                        'endRowIndex': 100,
                        'startColumnIndex': 3,
                        'endColumnIndex': 4
                    }],
                    'booleanRule': {
                        'condition': {
                            'type': 'NUMBER_LESS_THAN_OR_EQUAL',
                            'values': [{'userEnteredValue': '-0.01'}]
                        },
                        'format': {
                            'backgroundColor': {'red': 1.0, 'green': 0.8, 'blue': 0.8},
                            'textFormat': {
                                'bold': True,
                                'foregroundColor': {'red': 0.7, 'green': 0.0, 'blue': 0.0}
                            }
                        }
                    }
                },
                'index': 1
            }
        })
        
        return requests
    
    def _create_risk_metrics_formatting(self, sheet_id: int) -> List[Dict[str, Any]]:
        """Create risk metrics formatting."""
        requests = []
        
        # Risk level color scale
        requests.append({
            'addConditionalFormatRule': {
                'rule': {
                    'ranges': [{
                        'sheetId': sheet_id,
                        'startRowIndex': 0,
                        'endRowIndex': 100,
                        'startColumnIndex': 8,
                        'endColumnIndex': 9
                    }],
                    'gradientRule': {
                        'minpoint': {
                            'color': {'red': 0.8, 'green': 1.0, 'blue': 0.8},
                            'type': 'MIN'
                        },
                        'maxpoint': {
                            'color': {'red': 1.0, 'green': 0.8, 'blue': 0.8},
                            'type': 'MAX'
                        }
                    }
                },
                'index': 0
            }
        })
        
        return requests
    
    def _create_winrate_formatting(self, sheet_id: int) -> List[Dict[str, Any]]:
        """Create win rate formatting for analysis sheet."""
        requests = []
        
        # Win rate color scale
        requests.append({
            'addConditionalFormatRule': {
                'rule': {
                    'ranges': [{
                        'sheetId': sheet_id,
                        'startRowIndex': 0,
                        'endRowIndex': 100,
                        'startColumnIndex': 1,
                        'endColumnIndex': 2
                    }],
                    'gradientRule': {
                        'minpoint': {
                            'color': {'red': 1.0, 'green': 0.8, 'blue': 0.8},
                            'type': 'MIN'
                        },
                        'midpoint': {
                            'color': {'red': 1.0, 'green': 1.0, 'blue': 0.8},
                            'type': 'PERCENTILE',
                            'value': '50'
                        },
                        'maxpoint': {
                            'color': {'red': 0.8, 'green': 1.0, 'blue': 0.8},
                            'type': 'MAX'
                        }
                    }
                },
                'index': 0
            }
        })
        
        return requests
    
    def _create_performance_indicators_formatting(self, sheet_id: int) -> List[Dict[str, Any]]:
        """Create performance indicators formatting."""
        requests = []
        
        # Performance indicators with icons
        requests.append({
            'addConditionalFormatRule': {
                'rule': {
                    'ranges': [{
                        'sheetId': sheet_id,
                        'startRowIndex': 0,
                        'endRowIndex': 100,
                        'startColumnIndex': 2,
                        'endColumnIndex': 3
                    }],
                    'gradientRule': {
                        'minpoint': {
                            'color': {'red': 1.0, 'green': 0.8, 'blue': 0.8},
                            'type': 'MIN'
                        },
                        'maxpoint': {
                            'color': {'red': 0.8, 'green': 1.0, 'blue': 0.8},
                            'type': 'MAX'
                        }
                    }
                },
                'index': 0
            }
        })
        
        return requests
    
    def _create_statistical_formatting(self, sheet_id: int) -> List[Dict[str, Any]]:
        """Create statistical formatting."""
        requests = []
        
        # Statistical values formatting
        requests.append({
            'addConditionalFormatRule': {
                'rule': {
                    'ranges': [{
                        'sheetId': sheet_id,
                        'startRowIndex': 0,
                        'endRowIndex': 100,
                        'startColumnIndex': 3,
                        'endColumnIndex': 4
                    }],
                    'gradientRule': {
                        'minpoint': {
                            'color': {'red': 0.8, 'green': 0.8, 'blue': 1.0},
                            'type': 'MIN'
                        },
                        'maxpoint': {
                            'color': {'red': 1.0, 'green': 0.8, 'blue': 0.8},
                            'type': 'MAX'
                        }
                    }
                },
                'index': 0
            }
        })
        
        return requests
    
    def create_custom_format_rule(self, rule: FormatRule) -> Dict[str, Any]:
        """Create a custom formatting rule."""
        try:
            request = {
                'addConditionalFormatRule': {
                    'rule': {
                        'ranges': [{
                            'sheetId': self.enhanced_service._get_sheet_id(rule.range.split('!')[0]),
                            'startRowIndex': 0,
                            'endRowIndex': 1000,
                            'startColumnIndex': 0,
                            'endColumnIndex': 20
                        }],
                        'booleanRule': rule.condition,
                        'format': rule.style
                    },
                    'index': len(self.formatting_rules)
                }
            }
            
            self.formatting_rules.append(rule)
            return request
            
        except Exception as e:
            print(f"⚠️ Error creating custom format rule: {e}")
            return {}
    
    def remove_all_formatting(self, sheet_name: str) -> bool:
        """Remove all conditional formatting from a sheet."""
        try:
            sheet_id = self.enhanced_service._get_sheet_id(sheet_name)
            
            request = {
                'deleteConditionalFormatRule': {
                    'sheetId': sheet_id,
                    'index': 0
                }
            }
            
            self.service.spreadsheets().batchUpdate(
                spreadsheetId=self.spreadsheet_id,
                body={'requests': [request]}
            ).execute()
            
            print(f"✅ Removed all formatting from {sheet_name}")
            return True
            
        except Exception as e:
            print(f"⚠️ Error removing formatting: {e}")
            return False
    
    def get_formatting_summary(self) -> Dict[str, Any]:
        """Get summary of applied formatting rules."""
        return {
            'total_rules': len(self.formatting_rules),
            'rules': [
                {
                    'name': rule.name,
                    'range': rule.range,
                    'type': rule.format_type.value,
                    'enabled': rule.enabled
                }
                for rule in self.formatting_rules
            ]
        }
