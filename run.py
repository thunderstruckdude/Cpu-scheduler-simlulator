#!/usr/bin/env python3
"""
Quick launcher for CPU Scheduler Simulator.
Run this file to start the modern GUI.
"""

import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(__file__))

try:
    from gui import CPUSchedulerModernApp
    
    if __name__ == "__main__":
        print("Starting CPU Scheduler Simulator...")
        print("Loading modern interface...")
        app = CPUSchedulerModernApp()
        app.run()
except ImportError as e:
    print(f"Error importing modules: {e}")
    print("\nTrying to start basic interface instead...")
    try:
        from cpu_scheduler import CPUSchedulerApp
        app = CPUSchedulerApp()
        app.run()
    except Exception as e2:
        print(f"Failed to start application: {e2}")
        print("\nPlease make sure all files are present:")
        print("  - gui.py")
        print("  - cpu_scheduler.py")
        print("  - schedulers.py")
        print("  - theme.py")
        print("  - utils.py")
        sys.exit(1)
