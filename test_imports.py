"""
Test script to verify all imports work correctly - Windows Version
"""

import sys
import os

# Add current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from ipc.shared_memory import SharedMemory
    from ipc.sync_manager import SyncManager
    print("✅ IPC imports successful!")
    
    from visualization.process_monitor import ProcessMonitor
    print("✅ Visualization imports successful!")
    
    from roles.receptionist import ReceptionistRole
    from roles.doctor import DoctorRole
    from roles.nurse import NurseRole
    from roles.pharmacist import PharmacistRole
    print("✅ Role imports successful!")
    
    # Test shared memory initialization
    sm = SharedMemory()
    print("✅ SharedMemory initialization successful!")
    
    # Test sync manager
    sync = SyncManager()
    print("✅ SyncManager initialization successful!")
    
    print("\n🎉 All imports working correctly! You can run main.py now.")
    print("\nTo run the application:")
    print("1. python main.py")
    print("2. Or double-click run_hospital_os.bat")
    
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("Make sure all __init__.py files exist in these subdirectories:")
    print(" - ipc/__init__.py")
    print(" - roles/__init__.py") 
    print(" - visualization/__init__.py")
except Exception as e:
    print(f"❌ Other error: {e}")
    import traceback
    traceback.print_exc()

input("\nPress Enter to exit...")