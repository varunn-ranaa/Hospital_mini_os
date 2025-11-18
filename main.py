#!/usr/bin/env python3
"""
Hospital Mini OS - Operating System Concepts Simulation
A GUI-based hospital environment that demonstrates core OS principles
"""

import tkinter as tk
from tkinter import ttk
import sys
import os

# Add current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def main():
    """Main entry point for the Hospital Mini OS"""
    try:
        # Import after path setup
        from hospital_os import HospitalMiniOS
        
        # Create main window
        root = tk.Tk()
        root.title("Hospital Mini OS - Starting...")
        
        # Show splash screen
        splash = tk.Toplevel(root)
        splash.title("Hospital Mini OS")
        splash.geometry("500x300")
        splash.transient(root)
        splash.grab_set()
        splash.configure(bg='white')
        
        # Center splash screen
        splash.update_idletasks()
        x = (splash.winfo_screenwidth() - splash.winfo_reqwidth()) // 2
        y = (splash.winfo_screenheight() - splash.winfo_reqheight()) // 2
        splash.geometry(f"+{x}+{y}")
        
        # Splash content
        tk.Label(splash, text="🏥", font=('Arial', 48), bg='white').pack(pady=10)
        tk.Label(splash, text="Hospital Mini OS", 
                font=('Arial', 20, 'bold'), bg='white').pack(pady=5)
        tk.Label(splash, text="Operating System Concepts Simulation", 
                font=('Arial', 12), bg='white').pack(pady=5)
        
        # OS concepts list
        concepts_frame = tk.Frame(splash, bg='white')
        concepts_frame.pack(pady=10)
        
        concepts = [
            "• Process Creation & Management",
            "• Inter-Process Communication (IPC)", 
            "• Synchronization (Mutex, Semaphore)",
            "• Deadlock Detection & Resolution",
            "• Resource Sharing & Scheduling"
        ]
        
        for concept in concepts:
            tk.Label(concepts_frame, text=concept, font=('Arial', 9), 
                    bg='white', justify='left').pack(anchor='w')
        
        progress = ttk.Progressbar(splash, mode='indeterminate', length=300)
        progress.pack(pady=20)
        progress.start()
        
        tk.Label(splash, text="Initializing OS Simulation...", 
                font=('Arial', 9), bg='white').pack(pady=5)
        
        def start_main_app():
            splash.destroy()
            root.deiconify()
            app = HospitalMiniOS(root)
            
            # Center the main window
            root.update_idletasks()
            x = (root.winfo_screenwidth() - root.winfo_reqwidth()) // 2
            y = (root.winfo_screenheight() - root.winfo_reqheight()) // 2
            root.geometry(f"+{x}+{y}")
            
            root.title("🏥 Hospital Mini OS - Operating System Concepts Simulation")
            
        # Schedule main app start
        root.after(3000, start_main_app)
        root.withdraw()
        
        root.mainloop()
        
    except Exception as e:
        print(f"Failed to start Hospital Mini OS: {e}")
        import traceback
        traceback.print_exc()
        # Fallback simple error message
        root = tk.Tk()
        root.withdraw()
        tk.messagebox.showerror("Startup Error", 
                               f"Failed to start Hospital Mini OS:\n{str(e)}")
        raise

if __name__ == "__main__":
    main()