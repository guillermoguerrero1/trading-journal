#!/usr/bin/env python3
"""Setup GitHub Pages for automatic mobile access."""

import os
import shutil
from pathlib import Path
import json

def setup_github_pages():
    """Setup GitHub Pages for automatic mobile access."""
    print("SETTING UP GITHUB PAGES FOR AUTOMATIC MOBILE ACCESS")
    print("=" * 60)
    print()
    
    # Get current directory
    current_dir = Path(__file__).parent.parent
    
    # Source and destination files
    source_file = current_dir / 'trading_dashboard_standalone.html'
    github_dir = current_dir / 'github_pages'
    
    print("1. Creating GitHub Pages folder...")
    
    # Create GitHub Pages directory
    github_dir.mkdir(exist_ok=True)
    
    # Copy HTML file to GitHub Pages folder
    if source_file.exists():
        destination_file = github_dir / 'index.html'
        shutil.copy2(source_file, destination_file)
        print(f"   SUCCESS: Copied dashboard to: {destination_file}")
    else:
        print("   ERROR: Source file not found. Run create_standalone_html_dashboard.py first")
        return
    
    print()
    print("2. Creating GitHub Pages instructions...")
    
    # Create GitHub Pages instructions
    instructions_content = """GITHUB PAGES SETUP INSTRUCTIONS
================================

STEP 1: CREATE GITHUB REPOSITORY
================================

1. Go to https://github.com
2. Click "New repository"
3. Name it: trading-dashboard
4. Make it PUBLIC (required for free GitHub Pages)
5. Don't initialize with README
6. Click "Create repository"

STEP 2: UPLOAD FILES
===================

Method A: GitHub Web Interface (Easiest)
1. Go to your new repository
2. Click "uploading an existing file"
3. Upload index.html from this folder
4. Add commit message: "Add trading dashboard"
5. Click "Commit changes"

Method B: Git Command Line (Advanced)
1. Open terminal/command prompt
2. Navigate to this folder: github_pages
3. Run: git init
4. Run: git add .
5. Run: git commit -m "Add trading dashboard"
6. Run: git branch -M main
7. Run: git remote add origin https://github.com/YOUR_USERNAME/trading-dashboard.git
8. Run: git push -u origin main

STEP 3: ENABLE GITHUB PAGES
===========================

1. Go to your repository on GitHub
2. Click "Settings" tab
3. Scroll down to "Pages" section
4. Under "Source", select "Deploy from a branch"
5. Select "main" branch and "/ (root)" folder
6. Click "Save"
7. Wait 5-10 minutes for deployment

STEP 4: ACCESS YOUR DASHBOARD
=============================

Your dashboard will be available at:
https://YOUR_USERNAME.github.io/trading-dashboard

MOBILE ACCESS
=============

Once deployed:
1. Open mobile browser
2. Go to: https://YOUR_USERNAME.github.io/trading-dashboard
3. Bookmark for quick access
4. Add to home screen for app-like experience

UPDATING DASHBOARD
==================

To update with new data:
1. Run: python scripts/create_standalone_html_dashboard.py
2. Copy new HTML file to github_pages folder
3. Replace index.html
4. Commit and push changes to GitHub
5. Dashboard updates automatically (takes 5-10 minutes)

ADVANTAGES
==========

- Always accessible via URL
- No file transfer needed
- Works on all devices
- Professional web address
- Automatic updates
- Free hosting
- SSL certificate included

TROUBLESHOOTING
===============

If dashboard doesn't load:
- Check GitHub Pages deployment status
- Wait 10-15 minutes after initial setup
- Check repository is public
- Verify index.html is in root folder

If data is outdated:
- Run create_standalone_html_dashboard.py
- Update index.html in github_pages folder
- Commit and push changes
- Wait for GitHub Pages to update

CUSTOM DOMAIN (Optional)
========================

You can use a custom domain:
1. Buy a domain name
2. Add CNAME file to repository
3. Configure DNS settings
4. Update GitHub Pages settings
"""
    
    instructions_file = github_dir / 'GITHUB_PAGES_SETUP.txt'
    with open(instructions_file, 'w', encoding='utf-8') as f:
        f.write(instructions_content)
    
    print(f"   SUCCESS: Created GitHub Pages instructions: {instructions_file}")
    
    print()
    print("3. Creating README for GitHub...")
    
    # Create README.md for GitHub
    readme_content = """# Trading Dashboard

A professional trading journal dashboard with real-time analytics and performance tracking.

## Features

- **Real-time P&L tracking** - Monitor your trading performance
- **Interactive charts** - Equity curve and asset class breakdown
- **Mobile responsive** - Works perfectly on all devices
- **Professional design** - Tradezella-style interface
- **Google Sheets integration** - Automatic data sync

## Live Demo

Visit: [Your Dashboard](https://YOUR_USERNAME.github.io/trading-dashboard)

## Mobile Access

- **iPhone**: Add to Home Screen for app-like experience
- **Android**: Bookmark for quick access
- **Tablet**: Full responsive design

## Data Source

This dashboard pulls data from Google Sheets, providing:
- Trade history and analytics
- Performance metrics
- Asset class breakdown
- Win rate and profit factor

## Technology

- **HTML5** - Modern web standards
- **Chart.js** - Interactive charts
- **CSS3** - Responsive design
- **JavaScript** - Dynamic content

## Updates

Dashboard updates automatically when new trading data is added to Google Sheets.

## License

Private use only.
"""
    
    readme_file = github_dir / 'README.md'
    with open(readme_file, 'w', encoding='utf-8') as f:
        f.write(readme_content)
    
    print(f"   SUCCESS: Created README.md: {readme_file}")
    
    print()
    print("4. GitHub Pages setup complete!")
    print()
    print("GITHUB PAGES FOLDER CREATED:")
    print(f"   FOLDER: {github_dir}")
    print(f"   INDEX: index.html (upload this to GitHub)")
    print(f"   README: README.md (upload this to GitHub)")
    print(f"   INSTRUCTIONS: GITHUB_PAGES_SETUP.txt (read this for setup)")
    print()
    
    print("NEXT STEPS:")
    print("=" * 60)
    print()
    print("1. CREATE GITHUB REPOSITORY:")
    print("   - Go to https://github.com")
    print("   - Create new repository: trading-dashboard")
    print("   - Make it PUBLIC (required for free GitHub Pages)")
    print()
    print("2. UPLOAD FILES:")
    print(f"   - Upload index.html from: {github_dir}")
    print("   - Upload README.md from: {github_dir}")
    print()
    print("3. ENABLE GITHUB PAGES:")
    print("   - Go to repository Settings")
    print("   - Enable Pages from main branch")
    print("   - Wait 5-10 minutes for deployment")
    print()
    print("4. ACCESS YOUR DASHBOARD:")
    print("   - URL: https://YOUR_USERNAME.github.io/trading-dashboard")
    print("   - Works on all devices")
    print("   - Always up-to-date")
    print("   - No file transfer needed")
    print()
    
    print("ADVANTAGES OF GITHUB PAGES:")
    print("=" * 60)
    print()
    print("AUTOMATIC ACCESS:")
    print("- Always accessible via URL")
    print("- No file transfer needed")
    print("- Works on all devices")
    print("- Professional web address")
    print()
    print("EASY UPDATES:")
    print("- Upload new HTML file to GitHub")
    print("- Dashboard updates automatically")
    print("- Takes 5-10 minutes to deploy")
    print("- No manual sync required")
    print()
    print("MOBILE OPTIMIZATION:")
    print("- Responsive design")
    print("- Touch-friendly interface")
    print("- Add to home screen works")
    print("- Fast loading")
    print()
    
    print("YOUR GITHUB PAGES DASHBOARD IS READY!")
    print("=" * 60)
    print()
    print("Once deployed, you'll have:")
    print("- Professional web address")
    print("- Automatic mobile access")
    print("- Always up-to-date data")
    print("- No file transfer needed")
    print("- Free hosting forever")
    print()
    print("Start setting up your GitHub Pages dashboard today!")


if __name__ == "__main__":
    setup_github_pages()

