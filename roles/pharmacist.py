import tkinter as tk
from tkinter import ttk, messagebox
import json
import threading
import time
from datetime import datetime

class PharmacistRole:
    def __init__(self, parent, shared_memory, sync_manager):
        self.parent = parent
        self.shared_memory = shared_memory
        self.sync_manager = sync_manager
        self.frame = ttk.Frame(parent)
        self.last_refresh_time = None
        self.current_patients = {}  # Track current patients to avoid blinking
        self.auto_refresh_active = False  # Control flag for auto-refresh
        self.setup_ui()
        
    def setup_ui(self):
        """Setup pharmacist user interface"""
        # Title
        title_label = ttk.Label(self.frame, text="💊 Pharmacist - Medicine Dispensing", 
                               font=('Arial', 14, 'bold'))
        title_label.pack(pady=10)
        
        # Main frame
        main_frame = ttk.Frame(self.frame)
        main_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        # Patient prescriptions list
        script_frame = ttk.LabelFrame(main_frame, text="Patient Prescriptions - REAL TIME UPDATES")
        script_frame.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Treeview with checkbox
        self.script_tree = ttk.Treeview(script_frame, 
                                       columns=('Dispensed', 'Patient', 'ID', 'Status', 'Prescription'), 
                                       show='headings')
        self.script_tree.heading('Dispensed', text='✓')
        self.script_tree.heading('Patient', text='Patient')
        self.script_tree.heading('ID', text='ID')
        self.script_tree.heading('Status', text='Status')
        self.script_tree.heading('Prescription', text='Prescription')
        
        self.script_tree.column('Dispensed', width=50)
        self.script_tree.column('Patient', width=120)
        self.script_tree.column('ID', width=60)
        self.script_tree.column('Status', width=100)
        self.script_tree.column('Prescription', width=300)
        
        self.script_tree.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Bind click event for checkbox
        self.script_tree.bind('<Button-1>', self.on_tree_click)
        
        # Control buttons
        button_frame = ttk.Frame(script_frame)
        button_frame.pack(pady=5)
        
        ttk.Button(button_frame, text="🔄 SMART REFRESH", 
                  command=self.smart_refresh).pack(side='left', padx=5)
        
        ttk.Button(button_frame, text="✅ Toggle Dispensed", 
                  command=self.toggle_dispensed).pack(side='left', padx=5)
        
        ttk.Button(button_frame, text="📊 Show Data Status", 
                  command=self.show_data_status).pack(side='left', padx=5)
        
        ttk.Button(button_frame, text="💀 Simulate Deadlock", 
                  command=self.simulate_medicine_deadlock).pack(side='left', padx=5)
        
        # Auto-refresh toggle
        auto_frame = ttk.Frame(main_frame)
        auto_frame.pack(pady=5)
        
        self.auto_refresh_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(auto_frame, text="Smooth Auto-Refresh (No Blinking)", 
                       variable=self.auto_refresh_var,
                       command=self.toggle_auto_refresh).pack(side='left', padx=5)
        
        # Status label
        self.status_label = ttk.Label(main_frame, text="✅ READY - Smooth updates enabled", 
                                     foreground="green")
        self.status_label.pack(pady=5)
        
        # Load initial data
        self.smart_refresh()
        
        # Start smooth auto-refresh
        self.start_smooth_refresh()
        
    def smart_refresh(self):
        """Smart refresh that only updates changes - NO BLINKING"""
        try:
            # 🚨 SAFETY CHECK: Ensure Tkinter widgets still exist
            if not self.frame.winfo_exists():
                print("💊 SAFETY: Window closed, stopping refresh")
                self.auto_refresh_active = False
                return
                
            print("💊 SMART REFRESH: Checking for updates...")
            
            with self.sync_manager.patient_mutex:
                # Read fresh data
                with open(self.shared_memory.patient_file, 'r') as f:
                    patient_data = json.load(f)
                
                new_patients = {}
                current_tree_items = {}
                
                # 🚨 SAFETY CHECK: Ensure treeview exists
                if not self.script_tree.winfo_exists():
                    print("💊 SAFETY: Treeview destroyed, stopping refresh")
                    return
                
                # Get current items in tree
                for item in self.script_tree.get_children():
                    item_values = self.script_tree.item(item)['values']
                    if len(item_values) >= 3:  # Ensure we have enough values
                        patient_id = item_values[2]
                        current_tree_items[patient_id] = item
                
                # Process patients with prescriptions
                for patient in patient_data["patients"]:
                    if patient.get("prescription") and patient["prescription"].strip():
                        patient_id = patient["id"]
                        new_patients[patient_id] = patient
                        
                        # Check if patient already exists in tree
                        if patient_id in current_tree_items:
                            # UPDATE EXISTING ITEM (no visual change)
                            item = current_tree_items[patient_id]
                            current_values = self.script_tree.item(item)['values']
                            
                            # Only update if something changed
                            if (self.should_update_item(current_values, patient)):
                                dispensed = "✓" if patient.get("medicine_dispensed") else "✗"
                                display_status = "Dispensed" if patient.get("medicine_dispensed") else "Ready for Dispensing"
                                new_values = (dispensed, patient["name"], patient_id, 
                                            display_status, patient["prescription"])
                                self.script_tree.item(item, values=new_values)
                                print(f"💊 UPDATED: {patient['name']}")
                        else:
                            # ADD NEW ITEM
                            dispensed = "✓" if patient.get("medicine_dispensed") else "✗"
                            display_status = "Dispensed" if patient.get("medicine_dispensed") else "Ready for Dispensing"
                            
                            self.script_tree.insert('', 'end', 
                                                  values=(dispensed, patient["name"], patient_id, 
                                                         display_status, patient["prescription"]),
                                                  tags=(patient_id,))
                            print(f"💊 ADDED NEW: {patient['name']}")
                
                # Remove patients that no longer have prescriptions or were dispensed
                for patient_id, item in current_tree_items.items():
                    if patient_id not in new_patients:
                        self.script_tree.delete(item)
                        print(f"💊 REMOVED: Patient ID {patient_id}")
                
                total_count = len(new_patients)
                # 🚨 SAFETY CHECK: Ensure status label exists
                if self.status_label.winfo_exists():
                    self.status_label.config(text=f"✅ {total_count} patients with prescriptions", 
                                           foreground="green")
                
                self.current_patients = new_patients
                self.last_refresh_time = datetime.now()
                        
        except Exception as e:
            error_msg = f"❌ Refresh error: {e}"
            print(error_msg)
            # 🚨 SAFETY CHECK: Only update if label exists
            if hasattr(self, 'status_label') and self.status_label.winfo_exists():
                self.status_label.config(text=error_msg, foreground="red")
            
    def should_update_item(self, current_values, patient):
        """Check if item needs to be updated"""
        if len(current_values) < 5:
            return True
            
        current_dispensed = current_values[0] == "✓"
        new_dispensed = patient.get("medicine_dispensed", False)
        
        current_status = current_values[3]
        new_status = "Dispensed" if new_dispensed else "Ready for Dispensing"
        
        # Update if dispensed status changed or prescription changed
        return (current_dispensed != new_dispensed or 
                current_status != new_status)
            
    def show_data_status(self):
        """Show detailed data status for debugging"""
        try:
            with self.sync_manager.patient_mutex:
                with open(self.shared_memory.patient_file, 'r') as f:
                    patient_data = json.load(f)
                
                debug_info = "📊 CURRENT DATA STATUS:\n\n"
                debug_info += f"Total Patients: {len(patient_data['patients'])}\n"
                debug_info += f"Displayed in Pharmacist: {len(self.current_patients)}\n"
                debug_info += f"Last Refresh: {self.last_refresh_time.strftime('%H:%M:%S') if self.last_refresh_time else 'Never'}\n\n"
                
                prescription_count = 0
                for patient in patient_data["patients"]:
                    if patient.get("prescription"):
                        prescription_count += 1
                        debug_info += f"✅ {patient['name']} - '{patient['prescription'][:30]}...'\n"
                    else:
                        debug_info += f"❌ {patient['name']} - NO PRESCRIPTION\n"
                
                debug_info += f"\n📋 Summary: {prescription_count} patients with prescriptions"
                
                messagebox.showinfo("Data Status", debug_info)
                
        except Exception as e:
            messagebox.showerror("Error", f"Failed to read data: {e}")
            
    def on_tree_click(self, event):
        """Handle checkbox clicks"""
        item = self.script_tree.identify_row(event.y)
        column = self.script_tree.identify_column(event.x)
        
        if item and column == "#1":  # Checkbox column
            self.toggle_dispensed_item(item)
            
    def toggle_dispensed_item(self, item):
        """Toggle dispensed status for specific item"""
        try:
            # 🚨 SAFETY CHECK: Ensure treeview exists
            if not self.script_tree.winfo_exists():
                return
                
            current_values = self.script_tree.item(item)['values']
            patient_name = current_values[1]
            patient_id = current_values[2]
            
            with self.sync_manager.patient_mutex:
                with open(self.shared_memory.patient_file, 'r') as f:
                    data = json.load(f)
                
                patient_updated = False
                for patient in data["patients"]:
                    if patient["id"] == patient_id:
                        current_dispensed = patient.get("medicine_dispensed", False)
                        new_dispensed = not current_dispensed
                        
                        patient["medicine_dispensed"] = new_dispensed
                        if new_dispensed:
                            patient["status"] = "Medication Dispensed"
                            patient["dispensed_at"] = self.get_current_time()
                        else:
                            patient["status"] = "Diagnosed"
                        
                        patient_updated = True
                        
                        # Update just this item (no full refresh)
                        new_status = "✓" if new_dispensed else "✗"
                        display_status = "Dispensed" if new_dispensed else "Ready for Dispensing"
                        new_values = (new_status, patient["name"], patient_id, 
                                    display_status, patient["prescription"])
                        self.script_tree.item(item, values=new_values)
                        
                        print(f"💊 {patient['name']} -> {'DISPENSED' if new_dispensed else 'READY'}")
                        break
                
                if patient_updated:
                    with open(self.shared_memory.patient_file, 'w') as f:
                        json.dump(data, f, indent=2)
                    
                    action = "DISPENSED" if new_dispensed else "READY"
                    self.shared_memory.log_system_event("MEDICINE_UPDATE", "Pharmacist", 
                                                      f"Marked {patient_name} as {action}")
            
        except Exception as e:
            if self.frame.winfo_exists():  # Only show error if window exists
                messagebox.showerror("Error", f"Failed to update: {e}")
            
    def toggle_dispensed(self):
        """Toggle dispensed status for selected item"""
        selected = self.script_tree.selection()
        if not selected:
            messagebox.showerror("Error", "Please select a patient first")
            return
        self.toggle_dispensed_item(selected[0])
        
    def start_smooth_refresh(self):
        """Start smooth auto-refresh thread - THREAD SAFE"""
        self.auto_refresh_active = True
        
        def smooth_refresh_loop():
            while self.auto_refresh_active:
                try:
                    time.sleep(3)  # Check every 3 seconds
                    if self.auto_refresh_var.get() and self.auto_refresh_active:
                        # Use after() to run on main thread safely
                        if hasattr(self, 'frame') and self.frame.winfo_exists():
                            self.frame.after(0, self.smart_refresh)
                except Exception as e:
                    print(f"💊 Refresh thread error: {e}")
                    break
        
        # Start the thread
        refresh_thread = threading.Thread(target=smooth_refresh_loop, daemon=True)
        refresh_thread.start()
        
    def stop_auto_refresh(self):
        """Stop auto-refresh when window closes"""
        self.auto_refresh_active = False
        print("💊 Auto-refresh stopped")
        
    def toggle_auto_refresh(self):
        """Toggle auto-refresh"""
        if self.auto_refresh_var.get():
            if hasattr(self, 'status_label') and self.status_label.winfo_exists():
                self.status_label.config(text="✅ SMOOTH UPDATES ON - No blinking", foreground="green")
        else:
            if hasattr(self, 'status_label') and self.status_label.winfo_exists():
                self.status_label.config(text="⏸️ AUTO-REFRESH OFF - Click SMART REFRESH", foreground="orange")
            
    def simulate_medicine_deadlock(self):
        """Simulate deadlock between Doctor and Pharmacist"""
        deadlock_info = """
💀 RESOURCE SHARING DEADLOCK

DOCTOR 👨‍⚕️:
1. Has PATIENT_MUTEX (writing prescription)
2. Needs MEDICINE_MUTEX (check stock)

PHARMACIST 💊:
1. Has MEDICINE_MUTEX (checking stock)  
2. Needs PATIENT_MUTEX (read prescription)

⛔ RESULT: CIRCULAR WAITING → DEADLOCK!
"""
        messagebox.showwarning("💀 Deadlock Simulation", deadlock_info)
        
        threading.Thread(target=self._start_deadlock_simulation, daemon=True).start()
        
    def _start_deadlock_simulation(self):
        """Start deadlock simulation"""
        print("🚨 Starting deadlock simulation...")
        
        def pharmacist_process():
            self.sync_manager.medicine_mutex.acquire()
            print("💊 Pharmacist: Got MEDICINE_MUTEX")
            time.sleep(2)
            print("💊 Pharmacist: Waiting for PATIENT_MUTEX...")
            self.sync_manager.patient_mutex.acquire()  # Will deadlock
            print("💊 Pharmacist: ❌ Should not reach here")
            
        def doctor_process():
            time.sleep(1)
            self.sync_manager.patient_mutex.acquire()
            print("👨‍⚕️ Doctor: Got PATIENT_MUTEX")
            time.sleep(2)
            print("👨‍⚕️ Doctor: Waiting for MEDICINE_MUTEX...")
            self.sync_manager.medicine_mutex.acquire()  # Will deadlock
            print("👨‍⚕️ Doctor: ❌ Should not reach here")
            
        threading.Thread(target=pharmacist_process, daemon=True).start()
        threading.Thread(target=doctor_process, daemon=True).start()
        
    def get_current_time(self):
        return datetime.now().isoformat()
        
    def get_frame(self):
        return self.frame
        
    def cleanup(self):
        """Clean up resources when window closes"""
        self.stop_auto_refresh()
        print("💊 Pharmacist cleanup completed")