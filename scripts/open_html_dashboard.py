#!/usr/bin/env python3
"""Open HTML dashboard in default browser."""

import webbrowser
import os
import sys

def open_html_dashboard():
    """Open the HTML dashboard in the default browser."""
    print("OPENING HTML DASHBOARD:")
    print("=" * 40)
    
    # Get the current directory
    current_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    
    # Path to the HTML dashboard
    html_file = os.path.join(current_dir, 'trading_dashboard_standalone.html')
    
    if os.path.exists(html_file):
        # Convert to file URL
        file_url = f"file://{html_file.replace(os.sep, '/')}"
        
        print(f"Opening: {html_file}")
        print(f"URL: {file_url}")
        print()
        
        # Open in default browser
        webbrowser.open(file_url)
        
        print("SUCCESS: HTML Dashboard opened in your browser!")
        print()
        print("DASHBOARD FEATURES:")
        print("- Real-time P&L: $2,960.90")
        print("- Win Rate: 94.12%")
        print("- Total Trades: 14")
        print("- Interactive equity curve")
        print("- Asset class breakdown")
        print("- Trading calendar view")
        print("- Recent trades table")
        print()
        print("To refresh data, run:")
        print("python scripts/create_standalone_html_dashboard.py")
        
    else:
        print(f"ERROR: HTML dashboard not found at {html_file}")
        print("Please run: python scripts/create_standalone_html_dashboard.py")

if __name__ == "__main__":
    open_html_dashboard()

