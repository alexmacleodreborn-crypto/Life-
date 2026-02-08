#!/usr/bin/env python3
"""
Quick launcher for A7DO Auto Dashboard
"""

import subprocess
import sys

def main():
    print("🚀 Launching A7DO Auto Dashboard...")
    print("📊 Open your browser to the URL shown below")
    print("⏱️  Enable 'Auto-Run' in the sidebar for continuous growth and learning")
    print()
    
    try:
        subprocess.run([sys.executable, "-m", "streamlit", "run", "auto_dashboard.py"])
    except KeyboardInterrupt:
        print("\n👋 Dashboard stopped")

if __name__ == "__main__":
    main()