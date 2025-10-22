#!/usr/bin/env python3
"""
Launcher script for Indian Kids Screen Time Dashboard
Double-click this file or run: python launch_dashboard.py
"""

import subprocess
import sys
import os

def main():
    print("🚀 Starting Indian Kids Screen Time Dashboard...")
    print("📍 Location: http://localhost:8501")
    print("🛑 Press Ctrl+C in terminal to stop the server")
    print("-" * 50)
    
    try:
        # Run streamlit
        subprocess.run([sys.executable, "-m", "streamlit", "run", "app.py"], 
                      cwd=os.path.dirname(os.path.abspath(__file__)))
    except KeyboardInterrupt:
        print("\n👋 Dashboard stopped!")
    except Exception as e:
        print(f"❌ Error: {e}")
        input("Press Enter to close...")

if __name__ == "__main__":
    main()