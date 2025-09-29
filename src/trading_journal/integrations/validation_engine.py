"""Advanced data validation engine with custom rules for Google Sheets."""

import re
import sqlite3
from typing import Dict, List, Any, Optional, Callable, Union
from datetime import datetime, date
from dataclasses import dataclass, field
from enum import Enum
import json
from decimal import Decimal, InvalidOperation


class ValidationSeverity(Enum):
    """Validation severity levels."""
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


class ValidationRuleType(Enum):
    """Types of validation rules."""
    REQUIRED = "required"
    FORMAT = "format"
    RANGE = "range"
    PATTERN = "pattern"
    CUSTOM = "custom"
    DEPENDENCY = "dependency"
    BUSINESS_LOGIC = "business_logic"


@dataclass
class ValidationResult:
    """Result of a validation check."""
    rule_name: str
    field: str
    value: Any
    severity: ValidationSeverity
    message: str
    suggestion: Optional[str] = None
    row_number: Optional[int] = None


@dataclass
class ValidationRule:
    """A validation rule definition."""
    name: str
    rule_type: ValidationRuleType
    field: str
    condition: Union[str, Callable, Dict[str, Any]]
    severity: ValidationSeverity = ValidationSeverity.ERROR
    message: str = ""
    suggestion: Optional[str] = None
    dependencies: List[str] = field(default_factory=list)
    enabled: bool = True


class ValidationEngine:
    """Advanced validation engine with custom rules."""
    
    def __init__(self):
        self.rules: Dict[str, ValidationRule] = {}
        self.custom_validators: Dict[str, Callable] = {}
        self._setup_default_rules()
    
    def _setup_default_rules(self) -> None:
        """Setup default validation rules."""
        # Date validation
        self.add_rule(ValidationRule(
            name="date_format",
            rule_type=ValidationRuleType.FORMAT,
            field="date",
            condition=r"^\d{4}-\d{2}-\d{2}$",
            message="Date must be in YYYY-MM-DD format",
            suggestion="Use format like 2024-12-25"
        ))
        
        # Asset class validation
        self.add_rule(ValidationRule(
            name="asset_class_values",
            rule_type=ValidationRuleType.RANGE,
            field="asset_class",
            condition=["Stock", "Futures", "Options", "ETF"],
            message="Asset class must be one of: Stock, Futures, Options, ETF",
            suggestion="Choose from the dropdown list"
        ))
        
        # Trade type validation
        self.add_rule(ValidationRule(
            name="trade_type_values",
            rule_type=ValidationRuleType.RANGE,
            field="trade_type",
            condition=["BUY", "SELL"],
            message="Trade type must be BUY or SELL",
            suggestion="Use BUY for purchases, SELL for sales"
        ))
        
        # Quantity validation
        self.add_rule(ValidationRule(
            name="quantity_positive",
            rule_type=ValidationRuleType.RANGE,
            field="quantity",
            condition={"min": 0.01, "max": 1000000},
            message="Quantity must be positive",
            suggestion="Enter a positive number"
        ))
        
        # Price validation
        self.add_rule(ValidationRule(
            name="price_positive",
            rule_type=ValidationRuleType.RANGE,
            field="price",
            condition={"min": 0.01, "max": 100000},
            message="Price must be positive",
            suggestion="Enter a valid price"
        ))
        
        # Commission validation
        self.add_rule(ValidationRule(
            name="commission_non_negative",
            rule_type=ValidationRuleType.RANGE,
            field="commission",
            condition={"min": 0, "max": 1000},
            message="Commission cannot be negative",
            suggestion="Enter 0 if no commission"
        ))
        
        # Symbol validation
        self.add_rule(ValidationRule(
            name="symbol_format",
            rule_type=ValidationRuleType.PATTERN,
            field="symbol",
            condition=r"^[A-Z]{1,5}(\d{2,4})?[CP]?$",
            message="Symbol must be valid ticker format",
            suggestion="Use uppercase letters, optionally with numbers for futures/options"
        ))
        
        # Business logic rules
        self.add_rule(ValidationRule(
            name="options_require_strike",
            rule_type=ValidationRuleType.BUSINESS_LOGIC,
            field="strike_price",
            condition=self._validate_options_strike,
            message="Options trades require strike price",
            severity=ValidationSeverity.ERROR,
            dependencies=["asset_class", "strike_price"]
        ))
        
        self.add_rule(ValidationRule(
            name="options_require_expiration",
            rule_type=ValidationRuleType.BUSINESS_LOGIC,
            field="expiration_date",
            condition=self._validate_options_expiration,
            message="Options trades require expiration date",
            severity=ValidationSeverity.ERROR,
            dependencies=["asset_class", "expiration_date"]
        ))
        
        # Account validation
        self.add_rule(ValidationRule(
            name="account_required",
            rule_type=ValidationRuleType.REQUIRED,
            field="account",
            condition=True,
            message="Account name is required",
            suggestion="Enter account name or use 'Main Account'"
        ))
    
    def add_rule(self, rule: ValidationRule) -> None:
        """Add a validation rule."""
        self.rules[rule.name] = rule
        print(f"✅ Validation rule added: {rule.name}")
    
    def remove_rule(self, rule_name: str) -> bool:
        """Remove a validation rule."""
        if rule_name in self.rules:
            del self.rules[rule_name]
            print(f"🗑️ Validation rule removed: {rule_name}")
            return True
        return False
    
    def add_custom_validator(self, name: str, validator_func: Callable) -> None:
        """Add a custom validation function."""
        self.custom_validators[name] = validator_func
        print(f"✅ Custom validator added: {name}")
    
    def validate_row(self, row_data: Dict[str, Any], row_number: int = None) -> List[ValidationResult]:
        """Validate a single row of data."""
        results = []
        
        # Check if row has required fields
        required_fields = ["date", "symbol", "trade_type", "quantity", "price"]
        for field in required_fields:
            if field not in row_data or not row_data[field]:
                results.append(ValidationResult(
                    rule_name="required_field",
                    field=field,
                    value=row_data.get(field, ""),
                    severity=ValidationSeverity.ERROR,
                    message=f"Required field '{field}' is missing",
                    suggestion=f"Please provide a value for {field}",
                    row_number=row_number
                ))
        
        # Apply all enabled rules
        for rule_name, rule in self.rules.items():
            if not rule.enabled:
                continue
            
            if rule.field in row_data:
                field_value = row_data[rule.field]
                
                try:
                    is_valid, message = self._apply_rule(rule, field_value, row_data)
                    
                    if not is_valid:
                        results.append(ValidationResult(
                            rule_name=rule.name,
                            field=rule.field,
                            value=field_value,
                            severity=rule.severity,
                            message=message or rule.message,
                            suggestion=rule.suggestion,
                            row_number=row_number
                        ))
                
                except Exception as e:
                    results.append(ValidationResult(
                        rule_name=rule.name,
                        field=rule.field,
                        value=field_value,
                        severity=ValidationSeverity.ERROR,
                        message=f"Validation error: {str(e)}",
                        row_number=row_number
                    ))
        
        return results
    
    def validate_batch(self, rows: List[Dict[str, Any]]) -> Dict[str, List[ValidationResult]]:
        """Validate multiple rows of data."""
        results = {}
        
        for i, row in enumerate(rows, start=1):
            row_results = self.validate_row(row, i)
            results[f"row_{i}"] = row_results
        
        return results
    
    def _apply_rule(self, rule: ValidationRule, value: Any, context: Dict[str, Any]) -> tuple[bool, str]:
        """Apply a validation rule to a value."""
        if rule.rule_type == ValidationRuleType.REQUIRED:
            return self._validate_required(value, rule.condition)
        
        elif rule.rule_type == ValidationRuleType.FORMAT:
            return self._validate_format(value, rule.condition)
        
        elif rule.rule_type == ValidationRuleType.RANGE:
            return self._validate_range(value, rule.condition)
        
        elif rule.rule_type == ValidationRuleType.PATTERN:
            return self._validate_pattern(value, rule.condition)
        
        elif rule.rule_type == ValidationRuleType.CUSTOM:
            return self._validate_custom(value, rule.condition, context)
        
        elif rule.rule_type == ValidationRuleType.BUSINESS_LOGIC:
            return self._validate_business_logic(rule.condition, context)
        
        else:
            return True, ""
    
    def _validate_required(self, value: Any, condition: bool) -> tuple[bool, str]:
        """Validate required field."""
        is_valid = bool(value and str(value).strip())
        message = "" if is_valid else "This field is required"
        return is_valid, message
    
    def _validate_format(self, value: Any, pattern: str) -> tuple[bool, str]:
        """Validate field format."""
        if not value:
            return True, ""  # Skip empty values
        
        try:
            # Special handling for date format
            if pattern == r"^\d{4}-\d{2}-\d{2}$":
                datetime.strptime(str(value), '%Y-%m-%d')
                return True, ""
            else:
                is_valid = bool(re.match(pattern, str(value)))
                message = "" if is_valid else f"Invalid format. Expected pattern: {pattern}"
                return is_valid, message
        except ValueError:
            return False, f"Invalid date format. Use YYYY-MM-DD"
    
    def _validate_range(self, value: Any, condition: Union[List, Dict]) -> tuple[bool, str]:
        """Validate value is in allowed range or list."""
        if not value:
            return True, ""  # Skip empty values
        
        try:
            if isinstance(condition, list):
                # List of allowed values
                is_valid = str(value).upper() in [str(item).upper() for item in condition]
                message = "" if is_valid else f"Value must be one of: {', '.join(condition)}"
                return is_valid, message
            
            elif isinstance(condition, dict):
                # Numeric range validation
                num_value = float(value)
                
                if 'min' in condition and num_value < condition['min']:
                    return False, f"Value must be at least {condition['min']}"
                
                if 'max' in condition and num_value > condition['max']:
                    return False, f"Value must be at most {condition['max']}"
                
                return True, ""
            
            return True, ""
            
        except (ValueError, TypeError):
            return False, "Invalid numeric value"
    
    def _validate_pattern(self, value: Any, pattern: str) -> tuple[bool, str]:
        """Validate value against regex pattern."""
        if not value:
            return True, ""  # Skip empty values
        
        is_valid = bool(re.match(pattern, str(value)))
        message = "" if is_valid else f"Value does not match required pattern: {pattern}"
        return is_valid, message
    
    def _validate_custom(self, value: Any, condition: Callable, context: Dict[str, Any]) -> tuple[bool, str]:
        """Validate using custom function."""
        try:
            result = condition(value, context)
            if isinstance(result, tuple):
                return result
            else:
                return bool(result), ""
        except Exception as e:
            return False, f"Custom validation error: {str(e)}"
    
    def _validate_business_logic(self, condition: Callable, context: Dict[str, Any]) -> tuple[bool, str]:
        """Validate business logic rules."""
        try:
            result = condition(context)
            if isinstance(result, tuple):
                return result
            else:
                return bool(result), ""
        except Exception as e:
            return False, f"Business logic validation error: {str(e)}"
    
    def _validate_options_strike(self, context: Dict[str, Any]) -> tuple[bool, str]:
        """Validate that options have strike price."""
        asset_class = context.get('asset_class', '').upper()
        strike_price = context.get('strike_price', '')
        
        if asset_class == 'OPTIONS':
            if not strike_price or strike_price == '':
                return False, "Options trades require a strike price"
            try:
                float(strike_price)
                return True, ""
            except (ValueError, TypeError):
                return False, "Strike price must be a valid number"
        
        return True, ""
    
    def _validate_options_expiration(self, context: Dict[str, Any]) -> tuple[bool, str]:
        """Validate that options have expiration date."""
        asset_class = context.get('asset_class', '').upper()
        expiration_date = context.get('expiration_date', '')
        
        if asset_class == 'OPTIONS':
            if not expiration_date or expiration_date == '':
                return False, "Options trades require an expiration date"
            try:
                datetime.strptime(str(expiration_date), '%Y-%m-%d')
                return True, ""
            except ValueError:
                return False, "Expiration date must be in YYYY-MM-DD format"
        
        return True, ""
    
    def get_validation_summary(self, results: Dict[str, List[ValidationResult]]) -> Dict[str, Any]:
        """Get summary of validation results."""
        total_rows = len(results)
        total_errors = 0
        total_warnings = 0
        severity_counts = {severity.value: 0 for severity in ValidationSeverity}
        
        for row_results in results.values():
            for result in row_results:
                severity_counts[result.severity.value] += 1
                if result.severity == ValidationSeverity.ERROR:
                    total_errors += 1
                elif result.severity == ValidationSeverity.WARNING:
                    total_warnings += 1
        
        return {
            'total_rows': total_rows,
            'total_errors': total_errors,
            'total_warnings': total_warnings,
            'severity_breakdown': severity_counts,
            'is_valid': total_errors == 0
        }
    
    def export_rules(self, filepath: str) -> bool:
        """Export validation rules to JSON file."""
        try:
            rules_data = {}
            for name, rule in self.rules.items():
                rules_data[name] = {
                    'name': rule.name,
                    'rule_type': rule.rule_type.value,
                    'field': rule.field,
                    'condition': str(rule.condition),
                    'severity': rule.severity.value,
                    'message': rule.message,
                    'suggestion': rule.suggestion,
                    'dependencies': rule.dependencies,
                    'enabled': rule.enabled
                }
            
            with open(filepath, 'w') as f:
                json.dump(rules_data, f, indent=2)
            
            print(f"✅ Validation rules exported to: {filepath}")
            return True
            
        except Exception as e:
            print(f"❌ Failed to export rules: {e}")
            return False
    
    def import_rules(self, filepath: str) -> bool:
        """Import validation rules from JSON file."""
        try:
            with open(filepath, 'r') as f:
                rules_data = json.load(f)
            
            for name, rule_data in rules_data.items():
                rule = ValidationRule(
                    name=rule_data['name'],
                    rule_type=ValidationRuleType(rule_data['rule_type']),
                    field=rule_data['field'],
                    condition=rule_data['condition'],
                    severity=ValidationSeverity(rule_data['severity']),
                    message=rule_data['message'],
                    suggestion=rule_data.get('suggestion'),
                    dependencies=rule_data.get('dependencies', []),
                    enabled=rule_data.get('enabled', True)
                )
                self.rules[name] = rule
            
            print(f"✅ Validation rules imported from: {filepath}")
            return True
            
        except Exception as e:
            print(f"❌ Failed to import rules: {e}")
            return False
    
    def list_rules(self) -> List[Dict[str, Any]]:
        """List all validation rules."""
        return [
            {
                'name': rule.name,
                'type': rule.rule_type.value,
                'field': rule.field,
                'severity': rule.severity.value,
                'enabled': rule.enabled,
                'dependencies': rule.dependencies
            }
            for rule in self.rules.values()
        ]

