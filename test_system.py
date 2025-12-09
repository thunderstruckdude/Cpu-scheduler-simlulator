#!/usr/bin/env python3
"""
Test script to verify all modules can be imported and basic functionality works.
Run this to check if the application is ready to use.
"""

import sys

def test_imports():
    """Test if all modules can be imported."""
    print("Testing imports...")
    
    try:
        print("  ✓ Importing cpu_scheduler...")
        from cpu_scheduler import Process, FCFSScheduler, RRScheduler, MLFQScheduler
        
        print("  ✓ Importing schedulers...")
        from schedulers import PriorityScheduler, SJFScheduler, SRTFScheduler
        
        print("  ✓ Importing theme...")
        from theme import ModernTheme, ToolTip
        
        print("  ✓ Importing utils...")
        from utils import DataManager, ComparisonEngine, generate_sample_sets
        
        print("  ✓ Importing gui...")
        from gui import CPUSchedulerModernApp
        
        print("\n✓ All imports successful!")
        return True
    except ImportError as e:
        print(f"\n✗ Import failed: {e}")
        return False

def test_basic_functionality():
    """Test basic scheduling functionality."""
    print("\nTesting basic functionality...")
    
    try:
        from cpu_scheduler import Process, FCFSScheduler
        
        # Create test processes
        processes = [
            Process(1, 5, 0),
            Process(2, 3, 1),
            Process(3, 8, 2),
        ]
        
        print("  ✓ Created test processes")
        
        # Test FCFS
        scheduler = FCFSScheduler(processes)
        scheduler.run_full()
        stats = scheduler.get_statistics()
        
        print(f"  ✓ FCFS simulation completed")
        print(f"    - Total time: {stats['total_time']}")
        print(f"    - Avg waiting: {stats['avg_waiting_time']:.2f}")
        print(f"    - Context switches: {stats['context_switches']}")
        
        return True
    except Exception as e:
        print(f"\n✗ Functionality test failed: {e}")
        return False

def test_sample_sets():
    """Test sample set generation."""
    print("\nTesting sample sets...")
    
    try:
        from utils import generate_sample_sets
        
        samples = generate_sample_sets()
        print(f"  ✓ Generated {len(samples)} sample sets:")
        for name in samples.keys():
            print(f"    - {name}")
        
        return True
    except Exception as e:
        print(f"\n✗ Sample set test failed: {e}")
        return False

def test_theme():
    """Test theme system."""
    print("\nTesting theme system...")
    
    try:
        import tkinter as tk
        from theme import ModernTheme
        
        root = tk.Tk()
        root.withdraw()  # Hide window
        
        theme = ModernTheme(root, 'dark')
        print("  ✓ Dark theme initialized")
        
        theme.toggle_theme()
        print("  ✓ Theme toggle works")
        
        color = theme.get_process_color(1)
        print(f"  ✓ Process colors working (P1: {color})")
        
        root.destroy()
        return True
    except Exception as e:
        print(f"\n✗ Theme test failed: {e}")
        return False

def main():
    """Run all tests."""
    print("=" * 60)
    print("CPU Scheduler Simulator - System Check")
    print("=" * 60)
    
    results = []
    
    results.append(("Imports", test_imports()))
    results.append(("Basic Functionality", test_basic_functionality()))
    results.append(("Sample Sets", test_sample_sets()))
    results.append(("Theme System", test_theme()))
    
    print("\n" + "=" * 60)
    print("Test Summary")
    print("=" * 60)
    
    all_passed = True
    for test_name, passed in results:
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{test_name:.<40} {status}")
        if not passed:
            all_passed = False
    
    print("=" * 60)
    
    if all_passed:
        print("\n✓ All tests passed! The application is ready to use.")
        print("\nRun the application with:")
        print("  python3 gui.py        (Modern UI)")
        print("  python3 cpu_scheduler.py   (Simple UI)")
        print("  python3 run.py        (Auto-detect)")
        return 0
    else:
        print("\n✗ Some tests failed. Please check the errors above.")
        print("\nCommon fixes:")
        print("  - Install Tkinter: sudo apt-get install python3-tk")
        print("  - Check Python version: python3 --version (need 3.6+)")
        print("  - Make sure all files are present")
        return 1

if __name__ == "__main__":
    sys.exit(main())
