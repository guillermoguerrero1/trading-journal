#!/usr/bin/env python3
"""Simple mobile access setup for HTML dashboard."""

import os
import shutil
from pathlib import Path

def setup_mobile_simple():
    """Setup mobile access for the HTML dashboard."""
    print("SETTING UP MOBILE ACCESS FOR HTML DASHBOARD")
    print("=" * 60)
    print()
    
    # Get current directory
    current_dir = Path(__file__).parent.parent
    
    # Source and destination files
    source_file = current_dir / 'trading_dashboard_standalone.html'
    mobile_dir = current_dir / 'mobile_access'
    
    print("1. Creating mobile access folder...")
    
    # Create mobile access directory
    mobile_dir.mkdir(exist_ok=True)
    
    # Copy HTML file to mobile access folder
    if source_file.exists():
        destination_file = mobile_dir / 'trading_dashboard.html'
        shutil.copy2(source_file, destination_file)
        print(f"   SUCCESS: Copied dashboard to: {destination_file}")
    else:
        print("   ERROR: Source file not found. Run create_standalone_html_dashboard.py first")
        return
    
    print()
    print("2. Creating mobile instructions...")
    
    # Create mobile instructions file
    instructions_content = """MOBILE ACCESS INSTRUCTIONS
==========================

METHOD 1: DIRECT FILE TRANSFER (Easiest)
========================================

Step 1: Copy to Mobile Device
- Copy trading_dashboard.html from this folder to your phone
- Use USB cable, email, or cloud storage

Step 2: Open on Mobile
- Open file manager on your phone
- Navigate to the HTML file
- Tap to open in mobile browser

METHOD 2: CLOUD STORAGE (Recommended)
=====================================

Google Drive:
1. Upload trading_dashboard.html to Google Drive
2. Open Google Drive app on mobile
3. Tap the file to open in browser

OneDrive:
1. Upload trading_dashboard.html to OneDrive
2. Open OneDrive app on mobile
3. Tap the file to open in browser

METHOD 3: EMAIL ATTACHMENT
===========================

1. Email trading_dashboard.html to yourself
2. Open email on mobile
3. Download attachment
4. Open in mobile browser

MOBILE FEATURES
===============

RESPONSIVE DESIGN: Automatically adapts to all screen sizes
TOUCH-FRIENDLY: Optimized for mobile interactions
INTERACTIVE CHARTS: Work perfectly on mobile
CALENDAR VIEW: Optimized for touch
REAL DATA: All data from your Google Sheets

BROWSER COMPATIBILITY
=====================

SUPPORTED:
- Chrome Mobile
- Safari (iOS)
- Firefox Mobile
- Samsung Internet
- Edge Mobile

TOUCH INTERACTIONS
==================

- Tap calendar days for trading details
- Swipe to scroll through content
- Pinch to zoom if needed
- Touch-friendly hover effects

REFRESHING DATA ON MOBILE
=========================

To update with latest data:
1. Run on computer: python scripts/create_standalone_html_dashboard.py
2. Copy new HTML file to mobile
3. Replace old file on mobile device

TROUBLESHOOTING
===============

If dashboard doesn't load:
- Make sure you're using a modern mobile browser
- Try different browser (Chrome Mobile recommended)
- Check file is not corrupted during transfer
- Ensure stable internet connection for charts

SUCCESS INDICATORS
==================

SUCCESS when you see:
- Dashboard loads with gradient background
- Performance cards show your P&L data
- Charts are interactive and responsive
- Calendar shows September 2025 with trading day
- Recent trades table displays your trades
"""
    
    instructions_file = mobile_dir / 'MOBILE_INSTRUCTIONS.txt'
    with open(instructions_file, 'w', encoding='utf-8') as f:
        f.write(instructions_content)
    
    print(f"   SUCCESS: Created instructions: {instructions_file}")
    
    print()
    print("3. Mobile access setup complete!")
    print()
    print("MOBILE ACCESS FOLDER CREATED:")
    print(f"   FOLDER: {mobile_dir}")
    print(f"   DASHBOARD: trading_dashboard.html (copy this to your phone)")
    print(f"   INSTRUCTIONS: MOBILE_INSTRUCTIONS.txt (read this for detailed steps)")
    print()
    
    print("QUICK START FOR MOBILE:")
    print("=" * 60)
    print()
    print("1. COPY FILE TO PHONE:")
    print(f"   - Copy: {destination_file}")
    print("   - To your phone via USB, cloud storage, or email")
    print()
    print("2. OPEN ON MOBILE:")
    print("   - Open file manager on phone")
    print("   - Navigate to the HTML file")
    print("   - Tap to open in mobile browser")
    print()
    print("3. ENJOY YOUR MOBILE DASHBOARD!")
    print("   - Touch-friendly interface")
    print("   - All your trading data")
    print("   - Interactive charts")
    print("   - Mobile-optimized layout")
    print()
    
    print("ALTERNATIVE: CLOUD STORAGE")
    print("=" * 60)
    print()
    print("For easier access:")
    print("1. Upload trading_dashboard.html to Google Drive/OneDrive")
    print("2. Open cloud storage app on mobile")
    print("3. Tap file to open in browser")
    print("4. Bookmark for quick access")
    print()
    
    print("YOUR MOBILE DASHBOARD IS READY!")
    print("=" * 60)
    print()
    print("The dashboard is fully optimized for mobile with:")
    print("- Responsive design")
    print("- Touch-friendly interface") 
    print("- Interactive charts")
    print("- Your real trading data")
    print("- Professional appearance")
    print()
    print("Start accessing your trading dashboard on mobile today!")


if __name__ == "__main__":
    setup_mobile_simple()

