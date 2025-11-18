import tkinter as tk
from tkinter import ttk, messagebox
import threading
import os
import json
from datetime import datetime

# Import our modules
from ipc.shared_memory import SharedMemory
from ipc.sync_manager import SyncManager
from visualization.process_monitor import ProcessMonitor  

# Import roles
from roles.receptionist import ReceptionistRole
from roles.doctor import DoctorRole
from roles.nurse import NurseRole
from roles.pharmacist import PharmacistRole

class HospitalMiniOS:
    def __init__(self, root):
        self.root = root
        self.root.title("🏥 Hospital Mini OS - Operating System Concepts Simulation")
        self.root.geometry("1200x800")
        
        # Initialize IPC components
        self.shared_memory = SharedMemory()
        self.sync_manager = SyncManager()
        
        # Track open role windows
        self.role_windows = {}
        
        self.setup_ui()
        
        # Log system startup
        self.shared_memory.log_system_event("SYSTEM_START", "OS", "Hospital Mini OS started")
        
    def setup_ui(self):
        """Setup the main application interface"""
        # Main frame
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Header
        header_frame = ttk.Frame(main_frame)
        header_frame.pack(fill='x', pady=10)
        
        title_label = ttk.Label(header_frame, 
                               text="🏥 Hospital Mini Operating System", 
                               font=('Arial', 18, 'bold'))
        title_label.pack()
        
        subtitle_label = ttk.Label(header_frame,
                                  text="Simulating OS Concepts: Process Management, IPC, Synchronization, Deadlock",
                                  font=('Arial', 10))
        subtitle_label.pack()
        
        # Role selection buttons
        roles_frame = ttk.LabelFrame(main_frame, text="Hospital Roles - Process Simulation")
        roles_frame.pack(fill='x', pady=10)
        
        button_frame = ttk.Frame(roles_frame)
        button_frame.pack(pady=15)
        
        # Role buttons
        roles = [
            ("👩‍💼 Receptionist", self.open_receptionist, "#4CAF50"),
            ("👨‍⚕️ Doctor", self.open_doctor, "#2196F3"), 
            ("👩‍⚕️ Nurse", self.open_nurse, "#FF9800"),
            ("💊 Pharmacist", self.open_pharmacist, "#9C27B0"),
            ("📊 Process Monitor", self.open_process_monitor, "#607D8B")  # ✅ Name updated
        ]
        
        for role_name, command, color in roles:
            btn = tk.Button(button_frame, text=role_name, command=command,
                          bg=color, fg='white', font=('Arial', 10, 'bold'),
                          padx=20, pady=10, relief='raised', bd=3)
            btn.pack(side='left', padx=10)
            
        # System control frame
        control_frame = ttk.LabelFrame(main_frame, text="System Controls")
        control_frame.pack(fill='x', pady=10)
        
        ttk.Button(control_frame, text="🔄 Reset System", 
                  command=self.reset_system).pack(side='left', padx=5, pady=5)
        ttk.Button(control_frame, text="📋 Show System Log", 
                  command=self.show_system_log).pack(side='left', padx=5, pady=5)
        ttk.Button(control_frame, text="ℹ️  OS Concepts Help", 
                  command=self.show_help).pack(side='left', padx=5, pady=5)
        
        # Status bar
        status_frame = ttk.Frame(main_frame)
        status_frame.pack(fill='x', pady=5)
        
        self.status_label = ttk.Label(status_frame, 
                                     text="System Ready | Processes: 0 | Mutex: Unlocked | Semaphore: 2 available",
                                     relief='sunken', anchor='w', padding=5)
        self.status_label.pack(fill='x', padx=5, pady=2)
        
        # Information panel
        info_frame = ttk.LabelFrame(main_frame, text="System Information")
        info_frame.pack(fill='both', expand=True, pady=10)
        
        info_text = """
🏥 Hospital Mini OS - Real-time Operating System Simulation

ACTIVE COMPONENTS:
• Process Management: Each hospital role runs as independent process
• IPC (Inter-Process Communication): Shared JSON files simulate shared memory
• Synchronization: Mutex locks protect patient and medicine data
• Resource Management: Semaphores limit nurse monitoring sessions
• Deadlock Handling: Visual demonstration of circular waiting

CURRENT SIMULATION:
✓ Receptionist: Creates patient processes (process creation)
✓ Doctor: Accesses shared patient data with mutex locks (synchronization)  
✓ Nurse: Limited to 2 concurrent sessions (semaphore)
✓ Pharmacist: Manages shared medicine stock (resource sharing)
✓ Process Monitor: Live visualization of all running processes with CPU/Memory graphs

Click the role buttons above to start different processes and observe OS concepts in action!
        """
        
        info_text_widget = tk.Text(info_frame, wrap='word', height=12, padx=10, pady=10)
        info_text_widget.pack(fill='both', expand=True)
        info_text_widget.insert('1.0', info_text)
        info_text_widget.config(state='disabled')
        
        # Start status update thread
        self.update_status_thread()
        
    def open_receptionist(self):
        """Open Receptionist role window"""
        self.open_role_window("Receptionist", ReceptionistRole)
        
    def open_doctor(self):
        """Open Doctor role window"""
        self.open_role_window("Doctor", DoctorRole)
        
    def open_nurse(self):
        """Open Nurse role window with multiple window support"""
        # Count how many nurse windows are already open
        open_nurse_windows = [name for name in self.role_windows.keys() if name.startswith("Nurse")]
        
        if len(open_nurse_windows) >= 5:  # Increased limit for demo purposes
            messagebox.showwarning("Limit Reached", 
                                 "Maximum Nurse windows reached!\n\n"
                                 "Please close some Nurse windows before opening new ones.")
            return
        
        # Create unique nurse window name
        nurse_number = len(open_nurse_windows) + 1
        role_name = f"Nurse {nurse_number}"
        
        self.open_role_window(role_name, NurseRole)
        
    def open_pharmacist(self):
        """Open Pharmacist role window"""
        self.open_role_window("Pharmacist", PharmacistRole)
        
    def open_process_monitor(self):
        """Open Process Monitor with proper integration"""
        self.open_role_window("Process Monitor", ProcessMonitor)

    def open_role_window(self, role_name, role_class):
        """Open a role-specific window with better management"""
        if role_name in self.role_windows and self.role_windows[role_name].winfo_exists():
            # Bring existing window to front and focus
            window = self.role_windows[role_name]
            window.lift()
            window.focus_force()
            window.state('normal')  # Ensure it's not minimized
            return
        
        # Create new window
        window = tk.Toplevel(self.root)
        
        if role_name == "Process Monitor":
            window.title("Process Monitor - Hospital Mini OS")
            window.geometry("1200x800")
        else:
            window.title(f"{role_name} - Hospital Mini OS")
            # Set appropriate window size based on role
            if role_name.startswith("Nurse"):
                window.geometry("800x600")
            else:
                window.geometry("900x700")
        
        # Create role instance
        if role_name == "Process Monitor":
            # ProcessMonitor doesn't need shared_memory or sync_manager in constructor
            role_instance = role_class(window)
        else:
            role_instance = role_class(window, self.shared_memory, self.sync_manager)
            
            # Pack the frame for regular roles
            if hasattr(role_instance, 'get_frame'):
                role_instance.get_frame().pack(fill='both', expand=True, padx=10, pady=10)
        
        # Store reference
        self.role_windows[role_name] = window
        
        # Log process creation
        self.shared_memory.log_system_event("PROCESS_CREATION", "OS", 
                                          f"Started {role_name} process")
        
        # Handle window close
        def on_close():
            if role_name in self.role_windows:
                # If it's a nurse and monitoring, stop monitoring
                if role_name.startswith("Nurse") and hasattr(role_instance, 'monitoring'):
                    if role_instance.monitoring:
                        role_instance.stop_monitoring()
                
                # If it's a pharmacist, call cleanup
                if role_name == "Pharmacist" and hasattr(role_instance, 'cleanup'):
                    role_instance.cleanup()
                    
                # If it's Process Monitor, stop monitoring
                if role_name == "Process Monitor" and hasattr(role_instance, 'stop_monitoring'):
                    role_instance.stop_monitoring()
                    
                del self.role_windows[role_name]
            window.destroy()
            self.shared_memory.log_system_event("PROCESS_TERMINATION", "OS", 
                                              f"Terminated {role_name} process")
        
        window.protocol("WM_DELETE_WINDOW", on_close)
        
        # Position window slightly offset from main window
        self.position_window(window)

    def position_window(self, window):
        """Position new window offset from main window"""
        self.root.update_idletasks()
        
        # Get main window position
        x = self.root.winfo_x()
        y = self.root.winfo_y()
        
        # Offset new window
        window.geometry(f"+{x+50}+{y+50}")
        window.lift()
        window.focus_force()

    def global_deadlock_simulation(self):
        """Global deadlock simulation from main window"""
        result = self.sync_manager.simulate_deadlock()
        self.shared_memory.log_system_event("DEADLOCK", "System", "Global deadlock simulation started")
        messagebox.showinfo("Deadlock Simulation", result)
        
    def reset_system(self):
        """Reset the entire system"""
        if messagebox.askyesno("Reset System", 
                              "This will clear all patient data and reset the system.\nAre you sure?"):
            try:
                # Reinitialize shared memory files
                self.shared_memory._initialize_files()
                
                # Reset sync manager
                self.sync_manager = SyncManager()
                
                # Close all role windows
                for role_name, window in list(self.role_windows.items()):
                    if window.winfo_exists():
                        window.destroy()
                self.role_windows.clear()
                
                self.shared_memory.log_system_event("SYSTEM_RESET", "OS", "System reset completed")
                messagebox.showinfo("Success", "System reset successfully!")
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to reset system: {e}")
                
    def show_system_log(self):
        """Display system log"""
        log_window = tk.Toplevel(self.root)
        log_window.title("System Log - Hospital Mini OS")
        log_window.geometry("800x600")
        
        # Create text widget with scrollbar
        text_frame = ttk.Frame(log_window)
        text_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        text_widget = tk.Text(text_frame, wrap='word')
        scrollbar = ttk.Scrollbar(text_frame, orient='vertical', command=text_widget.yview)
        text_widget.configure(yscrollcommand=scrollbar.set)
        
        text_widget.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Load log data
        try:
            with open(self.shared_memory.system_log_file, 'r') as f:
                log_data = json.load(f)
                
            for log_entry in reversed(log_data["logs"]):  # Show latest first
                timestamp = log_entry["timestamp"][11:19]  # Extract time
                log_type = log_entry["type"]
                process = log_entry["process"]
                description = log_entry["description"]
                
                # Color coding based on log type
                if "ERROR" in log_type or "DEADLOCK" in log_type:
                    text_widget.insert('end', f"[{timestamp}] ", 'red')
                elif "START" in log_type or "CREATION" in log_type:
                    text_widget.insert('end', f"[{timestamp}] ", 'green')
                else:
                    text_widget.insert('end', f"[{timestamp}] ")
                    
                text_widget.insert('end', f"{process}: {description}\n")
                
            # Configure tags for colors
            text_widget.tag_configure('red', foreground='red')
            text_widget.tag_configure('green', foreground='green')
                
        except Exception as e:
            text_widget.insert('end', f"Error loading log: {e}")
            
        text_widget.config(state='disabled')
        
    def show_help(self):
        """Show OS concepts help"""
        help_text = """
🏥 Hospital Mini OS - Operating System Concepts Demonstration

CORE OS CONCEPTS SIMULATED:

1. PROCESS CREATION & MANAGEMENT
   • Each hospital role (Receptionist, Doctor, etc.) acts as separate process
   • Patient registration creates new patient processes
   • Process scheduling using FIFO queue

2. INTER-PROCESS COMMUNICATION (IPC)
   • Shared JSON files simulate shared memory segments
   • All roles access and modify common patient data
   • Real-time data synchronization between processes

3. SYNCHRONIZATION MECHANISMS
   • Mutex Locks: Prevent data corruption in shared patient files
   • Semaphores: Limit nurse monitoring to 2 simultaneous sessions
   • Thread-safe operations for all shared resources

4. DEADLOCK DETECTION & SIMULATION
   • Visual demonstration of circular waiting
   • Process A waits for Lock 2, Process B waits for Lock 1
   • Real-time deadlock detection and resolution

5. RESOURCE MANAGEMENT
   • Shared memory management for patient records
   • Medicine stock management with access control
   • CPU scheduling simulation with process queues

6. REAL-TIME PROCESS MONITORING
   • Live process activity tracking with PID, CPU, Memory usage
   • Real-time graphs for CPU and Memory utilization
   • Process selection and detailed monitoring

HOW TO EXPERIMENT:

1. Click different role buttons to start multiple processes
2. Use Receptionist to create patient processes
3. Observe how Doctor and Nurse access shared data with locks
4. Try starting more than 2 Nurses to see semaphore in action
5. Use Process Monitor to see live process visualization with graphs
6. Simulate deadlock to see circular waiting in action

This simulation demonstrates real OS concepts used in modern operating systems!
        """
        
        help_window = tk.Toplevel(self.root)
        help_window.title("OS Concepts Help - Hospital Mini OS")
        help_window.geometry("700x600")
        
        # Create frame with scrollbar
        main_frame = ttk.Frame(help_window)
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        text_widget = tk.Text(main_frame, wrap='word', padx=10, pady=10, font=('Arial', 10))
        scrollbar = ttk.Scrollbar(main_frame, orient='vertical', command=text_widget.yview)
        text_widget.configure(yscrollcommand=scrollbar.set)
        
        text_widget.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        text_widget.insert('1.0', help_text)
        text_widget.config(state='disabled')
        
    def update_status_thread(self):
        """Thread for updating status bar"""
        def update():
            while True:
                try:
                    # Get sync status
                    status = self.sync_manager.get_sync_status()
                    
                    # Count active processes (role windows)
                    active_processes = len(self.role_windows)
                    
                    # Count nurse windows specifically
                    nurse_windows = len([name for name in self.role_windows.keys() if name.startswith("Nurse")])
                    
                    # Build status text
                    mutex_status = "Locked" if status['patient_mutex_locked'] else "Unlocked"
                    semaphore_value = status['nurse_semaphore_value']
                    queue_length = status['queue_length']
                    deadlock_status = "🚨 DEADLOCK" if status['deadlock_active'] else "Normal"
                    
                    status_text = (f"System: {deadlock_status} | Active Processes: {active_processes} | "
                                 f"Nurse Windows: {nurse_windows} | Patient Mutex: {mutex_status} | "
                                 f"Nurse Semaphore: {semaphore_value}/2 | Process Queue: {queue_length} waiting")
                    
                    self.status_label.config(text=status_text)
                    
                    # Update every 2 seconds
                    threading.Event().wait(2)
                    
                except Exception as e:
                    print(f"Status update error: {e}")
                    threading.Event().wait(5)
                    
        thread = threading.Thread(target=update, daemon=True)
        thread.start()

def main():
    """Main entry point"""
    root = tk.Tk()
    app = HospitalMiniOS(root)
    root.mainloop()

if __name__ == "__main__":
    main()