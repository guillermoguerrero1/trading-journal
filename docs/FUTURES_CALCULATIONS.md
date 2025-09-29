# Futures P&L Calculations Guide

## 📊 **Proper Futures Calculations**

The Trading Journal now includes accurate futures P&L calculations using proper contract specifications and industry-standard formulas.

## 🎯 **Futures Contract Specifications**

### **NQ (E-mini NASDAQ-100)**
- **Contract Size**: $20 × Nasdaq-100 Index
- **Tick Size**: 0.25 points = $5 per tick
- **Point Value**: 1.00 = $20 per contract
- **Volatility**: High - moves faster and more wildly than ES

### **ES (E-mini S&P 500)**
- **Contract Size**: $50 × S&P 500 Index
- **Tick Size**: 0.25 points = $12.50 per tick
- **Point Value**: 1.00 = $50 per contract
- **Volatility**: Moderate - most liquid futures contract

### **YM (E-mini Dow Jones)**
- **Contract Size**: $5 × Dow Jones Industrial Average
- **Tick Size**: 1.0 points = $5 per tick
- **Point Value**: 1.00 = $5 per contract
- **Volatility**: Moderate - follows Dow Jones index

### **RTY (E-mini Russell 2000)**
- **Contract Size**: $50 × Russell 2000 Index
- **Tick Size**: 0.10 points = $5 per tick
- **Point Value**: 1.00 = $50 per contract
- **Volatility**: High - small-cap index

## 🧮 **P&L Calculation Formulas**

### **Point Value Method**
```
P&L = (Current Price - Entry Price) × Quantity × Point Value
```

### **Tick Value Method**
```
P&L = (Price Difference in Ticks) × Tick Value × Quantity
Price Difference in Ticks = (Current Price - Entry Price) ÷ Tick Size
```

### **Market Value Calculation**
```
Market Value = Current Price × Quantity × Point Value
```

## 📈 **Example Calculations**

### **NQ Example**
```
Entry: 15,000 points
Current: 15,100 points (+100 points)
Quantity: 1 contract

Point Method: 100 × 1 × $20 = $2,000
Tick Method: (100 ÷ 0.25) × $5 × 1 = 400 ticks × $5 = $2,000
Market Value: 15,100 × 1 × $20 = $302,000
```

### **ES Example**
```
Entry: 4,500 points
Current: 4,600 points (+100 points)
Quantity: 1 contract

Point Method: 100 × 1 × $50 = $5,000
Tick Method: (100 ÷ 0.25) × $12.50 × 1 = 400 ticks × $12.50 = $5,000
Market Value: 4,600 × 1 × $50 = $230,000
```

### **YM Example**
```
Entry: 35,000 points
Current: 35,100 points (+100 points)
Quantity: 1 contract

Point Method: 100 × 1 × $5 = $500
Tick Method: (100 ÷ 1.0) × $5 × 1 = 100 ticks × $5 = $500
Market Value: 35,100 × 1 × $5 = $175,500
```

## 🔧 **Implementation Details**

### **Database Schema**
The instruments table includes:
- `contract_size`: Dollar value per point
- `tick_size`: Minimum price movement
- `tick_value`: Dollar value per tick
- `point_value`: Dollar value per point (usually same as contract_size)

### **Enhanced Dashboard Calculations**
```python
# Futures P&L calculation
if asset_class == 'Futures':
    # Market value = price × quantity × point_value
    market_value = quantity * current_price * point_value
    
    # P&L = price_difference × quantity × point_value
    unrealized_pnl = (current_price - avg_price) * quantity * point_value
    
    # Tick-based P&L for precision
    price_diff_ticks = (current_price - avg_price) / tick_size
    tick_pnl = price_diff_ticks * tick_value * quantity
```

## 📊 **Dashboard Display**

The enhanced dashboard now shows:
- **Market Value**: Current position value using point value
- **Unrealized P&L**: Profit/loss using proper futures calculations
- **Tick P&L**: Additional precision using tick-based calculations
- **Contract Details**: Point value, tick size, and tick value

## 🎯 **Key Benefits**

### **Accuracy**
- ✅ **Industry-standard calculations** using proper contract specifications
- ✅ **Point value method** for market value and P&L
- ✅ **Tick value method** for precise calculations
- ✅ **Contract-specific multipliers** for each futures instrument

### **Transparency**
- ✅ **Clear calculation methods** displayed in dashboard
- ✅ **Contract specifications** shown for each position
- ✅ **Multiple calculation approaches** (point and tick methods)
- ✅ **Real-time updates** with proper futures math

### **Professional Grade**
- ✅ **CME specifications** for all major futures contracts
- ✅ **Proper risk management** with accurate P&L calculations
- ✅ **Portfolio tracking** with correct notional values
- ✅ **Performance analysis** using industry-standard formulas

## 🚀 **Usage Examples**

### **View Current Positions**
```bash
python scripts/test_futures_calculations.py
```

### **Update Contract Specifications**
```bash
python scripts/update_futures_specs.py
```

### **Enhanced Dashboard**
```bash
python scripts/manage_journal.py
# Choose option 6: Update Enhanced Dashboard (Analytics)
```

## 📋 **Supported Futures Contracts**

| Symbol | Name | Point Value | Tick Size | Tick Value | Exchange |
|--------|------|-------------|-----------|------------|----------|
| NQ | E-mini NASDAQ-100 | $20 | 0.25 | $5 | CME |
| ES | E-mini S&P 500 | $50 | 0.25 | $12.50 | CME |
| YM | E-mini Dow Jones | $5 | 1.0 | $5 | CME |
| RTY | E-mini Russell 2000 | $50 | 0.10 | $5 | CME |
| CL | Crude Oil | $1,000 | 0.01 | $10 | NYMEX |
| GC | Gold | $100 | 0.10 | $10 | COMEX |
| NG | Natural Gas | $10,000 | 0.001 | $10 | NYMEX |

## ⚠️ **Important Notes**

1. **Point Value vs Contract Size**: Usually the same, but point value is used for calculations
2. **Tick Precision**: Use tick-based calculations for precise P&L tracking
3. **Market Hours**: Futures have specific trading hours and settlement times
4. **Margin Requirements**: Not tracked in this system - check with your broker
5. **Settlement**: Futures contracts have expiration dates and settlement procedures

Your Trading Journal now provides **professional-grade futures calculations** with accurate P&L tracking! 🎉


