import tkinter as tk
from tkinter import ttk, messagebox
import json
import threading
import time
import random
from collections import deque

class NurseRole:
    def __init__(self, parent, shared_memory, sync_manager):
        self.parent = parent
        self.shared_memory = shared_memory
        self.sync_manager = sync_manager
        self.monitoring = False
        self.current_patient = None
        self.current_patient_id = None
        self.nurse_id = f"Nurse_{random.randint(1000, 9999)}"  # Unique ID for each nurse
        self.auto_update_active = True  # Control flag for auto-updates
        
        self.frame = ttk.Frame(parent)
        self.setup_ui()
        
        # Handle window close event
        self.parent.protocol("WM_DELETE_WINDOW", self.on_window_close)
        
    def on_window_close(self):
        """Handle window closing - release semaphore if monitoring"""
        self.cleanup()
        self.parent.destroy()
        
    def cleanup(self):
        """Clean up resources when window closes"""
        self.auto_update_active = False
        if self.monitoring:
            self.stop_monitoring()
        print(f"🧹 {self.nurse_id} cleanup completed")
        
    def setup_ui(self):
        """Setup nurse user interface"""
        # Title with unique nurse ID
        title_label = ttk.Label(self.frame, text=f"👩‍⚕️ {self.nurse_id} - Patient Monitoring", 
                               font=('Arial', 14, 'bold'))
        title_label.pack(pady=10)
        
        # Semaphore status
        status_frame = ttk.Frame(self.frame)
        status_frame.pack(fill='x', padx=10, pady=5)
        
        self.semaphore_label = ttk.Label(status_frame, text="Semaphore Status: Available", 
                                        foreground="green", font=('Arial', 10, 'bold'))
        self.semaphore_label.pack(side='left')
        
        # Show available slots
        self.slots_label = ttk.Label(status_frame, text="", foreground="blue")
        self.slots_label.pack(side='left', padx=20)
        self.update_slots_display()
        
        # Patient selection
        selection_frame = ttk.LabelFrame(self.frame, text="Select Patient for Monitoring")
        selection_frame.pack(fill='x', padx=10, pady=5)
        
        ttk.Label(selection_frame, text="Choose Patient:").pack(side='left', padx=5)
        self.patient_var = tk.StringVar()
        self.patient_combo = ttk.Combobox(selection_frame, textvariable=self.patient_var, state="readonly", width=30)
        self.patient_combo.pack(side='left', padx=5, fill='x', expand=True)
        
        # Monitoring control
        control_frame = ttk.Frame(selection_frame)
        control_frame.pack(side='left', padx=5)
        
        self.monitor_button = ttk.Button(control_frame, text="Start Monitoring", 
                                        command=self.toggle_monitoring)
        self.monitor_button.pack(side='left', padx=2)
        
        ttk.Button(control_frame, text="Refresh List", 
                  command=self.load_patients).pack(side='left', padx=2)
        
        # Graph frame
        self.graph_frame = ttk.LabelFrame(self.frame, text="📊 Live Patient Vitals - Real-time Monitoring")
        self.graph_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        # Current patient info
        self.info_frame = ttk.Frame(self.graph_frame)
        self.info_frame.pack(fill='x', padx=5, pady=5)
        
        # Create canvas for graphs
        self.canvas_frame = ttk.Frame(self.graph_frame)
        self.canvas_frame.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Alert frame
        self.alert_frame = ttk.Frame(self.frame)
        self.alert_frame.pack(fill='x', padx=10, pady=5)
        
        # Instructions
        instructions = ttk.Label(self.frame, 
                               text="💡 Tip: Only 2 nurses can monitor simultaneously. Multiple nurses can monitor the same patient.",
                               font=('Arial', 9), foreground='gray', wraplength=600)
        instructions.pack(pady=5)
        
        # Load initial patient list
        self.load_patients()
        self.start_slots_monitor()
        
    def update_slots_display(self):
        """Update the semaphore slots display - THREAD SAFE"""
        try:
            # 🚨 SAFETY CHECK: Ensure widgets still exist
            if not hasattr(self, 'slots_label') or not self.slots_label.winfo_exists():
                return
                
            available_slots = self.sync_manager.nurse_semaphore._value
            total_slots = 2
            self.slots_label.config(text=f"Available Slots: {available_slots}/{total_slots}")
        except Exception as e:
            # If error occurs, don't try to update the widget
            pass
        
    def start_slots_monitor(self):
        """Start monitoring semaphore slots - THREAD SAFE"""
        def monitor():
            while self.auto_update_active:
                try:
                    # Use after() to run on main thread safely
                    if hasattr(self, 'parent') and self.parent.winfo_exists():
                        self.parent.after(0, self.update_slots_display)
                    time.sleep(1)
                except Exception as e:
                    break
                    
        thread = threading.Thread(target=monitor, daemon=True)
        thread.start()
        
    def load_patients(self):
        """Load patients for monitoring - SIMPLE VERSION"""
        try:
            with self.sync_manager.patient_mutex:
                data = self.shared_memory.get_patient_data()
                    
                # Show ALL diagnosed patients (no filtering for demo purposes)
                diagnosed_patients = [p for p in data["patients"] if p["status"] == "Diagnosed"]
                
                patient_names = [f"{p['name']} (ID: {p['id']})" for p in diagnosed_patients]
                
                self.patient_combo['values'] = patient_names
                
                print(f"✅ {self.nurse_id}: Loaded {len(diagnosed_patients)} diagnosed patients")
                
                # Auto-select first patient if available
                if diagnosed_patients and not self.patient_var.get():
                    self.patient_var.set(patient_names[0])
                    
        except Exception as e:
            print(f"❌ Error loading patients: {e}")
            # Show error in dropdown
            self.patient_combo['values'] = ["No patients available - Diagnose patients first"]
            
    def toggle_monitoring(self):
        """Start or stop patient monitoring"""
        if self.monitoring:
            self.stop_monitoring()
        else:
            self.start_monitoring()
            
    def start_monitoring(self):
        """Start monitoring patient with semaphore and read locks"""
        selected = self.patient_var.get()
        if not selected or "No patients available" in selected:
            messagebox.showerror("Error", "Please select a patient first. Use Doctor to diagnose patients.")
            return
            
        # Try to acquire semaphore
        acquired = self.sync_manager.acquire_nurse_slot(self.nurse_id)
        
        if not acquired:
            messagebox.showwarning("Resource Busy", 
                                 f"🚨 SEMAPHORE BLOCKED!\n\n"
                                 f"No available monitoring slots!\n"
                                 f"Only 2 nurses can monitor simultaneously.\n\n"
                                 f"Available slots: {self.sync_manager.nurse_semaphore._value}/2\n"
                                 f"Close another nurse window to free up a slot.")
            return
            
        # Extract patient name and ID safely
        try:
            # Handle format: "Patient Name (ID: 123)"
            if " (ID:" in selected:
                patient_name = selected.split(" (ID:")[0].strip()
                patient_id = int(selected.split("(ID: ")[1].rstrip(')'))
            else:
                patient_name = selected.strip()
                patient_id = None
        except:
            messagebox.showerror("Error", "Invalid patient selection")
            self.sync_manager.release_nurse_slot(self.nurse_id)
            return
            
        # Load patient data
        try:
            with self.sync_manager.patient_mutex:
                data = self.shared_memory.get_patient_data()
                    
                # Find patient by name
                self.current_patient = next((p for p in data["patients"] if p["name"] == patient_name), None)
                
            if not self.current_patient:
                messagebox.showerror("Error", "Patient not found in database")
                self.sync_manager.release_nurse_slot(self.nurse_id)
                return
                
            # Store patient ID
            self.current_patient_id = self.current_patient["id"]
                
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load patient data: {e}")
            self.sync_manager.release_nurse_slot(self.nurse_id)
            return
            
        # Acquire patient read lock (multiple nurses can monitor same patient)
        if not self.sync_manager.acquire_patient_read_lock(self.current_patient_id, self.nurse_id):
            messagebox.showerror("Error", "Failed to acquire patient monitoring lock")
            self.sync_manager.release_nurse_slot(self.nurse_id)
            return
            
        self.monitoring = True
        self.monitor_button.config(text="Stop Monitoring")
        self.semaphore_label.config(text="Semaphore Status: MONITORING (Slot Acquired)", foreground="red")
        
        # Update patient info display with monitoring status
        self.show_patient_info_with_monitoring(patient_name)
        
        # Start graphical monitoring
        self.start_graphical_monitoring(patient_name)
        
        # Log system event
        self.shared_memory.log_system_event("MONITOR_START", self.nurse_id, 
                                          f"Started monitoring patient: {patient_name} (ID: {self.current_patient_id})")
        
        print(f"🎯 {self.nurse_id} started monitoring {patient_name} (ID: {self.current_patient_id})")
        
    def show_patient_info_with_monitoring(self, patient_name):
        """Show current patient information with monitoring status"""
        for widget in self.info_frame.winfo_children():
            widget.destroy()
        
        # Get current monitoring status
        monitoring_status = self.sync_manager.get_patient_monitoring_status(self.current_patient_id)
        other_nurses = [n for n in monitoring_status['monitoring_nurses'] if n != self.nurse_id]
        
        if other_nurses:
            monitoring_text = f"👥 Multiple Nurses Monitoring: {', '.join(other_nurses)}"
            color = 'blue'
        else:
            monitoring_text = "👤 Single Nurse Monitoring"
            color = 'green'
        
        info_text = f"Currently Monitoring: {patient_name} | Nurse ID: {self.nurse_id}\n{monitoring_text}"
        info_label = ttk.Label(self.info_frame, text=info_text, 
                              font=('Arial', 10, 'bold'), foreground=color, justify='center')
        info_label.pack()
        
    def start_graphical_monitoring(self, patient_name):
        """Start graphical sensor monitoring"""
        # Clear previous graph
        for widget in self.canvas_frame.winfo_children():
            widget.destroy()
        
        # Create sensor graph
        self.sensor_graph = SensorGraph(self.canvas_frame, patient_name, self.nurse_id)
        
        # Start monitoring thread
        self.monitoring_thread = threading.Thread(target=self.monitor_vitals_graphical, daemon=True)
        self.monitoring_thread.start()

    def monitor_vitals_graphical(self):
        """Monitor patient vitals and update graphical display"""
        while self.monitoring and self.auto_update_active:
            try:
                # Generate realistic vital signs
                hr = random.randint(65, 125)
                temp = round(random.uniform(97.0, 101.5), 1)
                systolic = random.randint(110, 145)
                diastolic = random.randint(65, 95)
                
                # Check for critical values
                alerts = []
                if hr > 100:
                    alerts.append(f"High Heart Rate: {hr} bpm")
                if temp > 100:
                    alerts.append(f"High Temperature: {temp}°F")
                if systolic > 130:
                    alerts.append(f"High Blood Pressure: {systolic}/{diastolic}")
                
                # Update graphical display in main thread
                if hasattr(self, 'parent') and self.parent.winfo_exists():
                    self.parent.after(0, lambda: self.sensor_graph.update_values(hr, temp, systolic, diastolic, alerts))
                
                time.sleep(1)  # Update every 1 second for smooth animation
                
            except Exception as e:
                print(f"Monitoring error: {e}")
                break

    def stop_monitoring(self):
        """Stop monitoring patient"""
        if not self.monitoring:
            return
            
        self.monitoring = False
        self.monitor_button.config(text="Start Monitoring")
        self.semaphore_label.config(text="Semaphore Status: Available", foreground="green")
        
        # Release patient read lock
        if hasattr(self, 'current_patient_id'):
            self.sync_manager.release_patient_read_lock(self.current_patient_id, self.nurse_id)
        
        # Release semaphore
        self.sync_manager.release_nurse_slot(self.nurse_id)
        
        # Clear displays
        for widget in self.graph_frame.winfo_children():
            widget.destroy()
        for widget in self.alert_frame.winfo_children():
            widget.destroy()
            
        # Recreate graph frame
        self.info_frame = ttk.Frame(self.graph_frame)
        self.info_frame.pack(fill='x', padx=5, pady=5)
        
        self.canvas_frame = ttk.Frame(self.graph_frame)
        self.canvas_frame.pack(fill='both', expand=True, padx=5, pady=5)
            
        # Log system event
        if self.current_patient:
            self.shared_memory.log_system_event("MONITOR_STOP", self.nurse_id, 
                                              f"Stopped monitoring patient: {self.current_patient['name']}")
            print(f"🛑 {self.nurse_id} stopped monitoring {self.current_patient['name']}")
            
        self.current_patient = None
        self.current_patient_id = None
        
        # Reload patients list
        self.load_patients()
            
    def get_frame(self):
        return self.frame


class SensorGraph:
    def __init__(self, parent, patient_name, nurse_id, width=700, height=400):
        self.parent = parent
        self.patient_name = patient_name
        self.nurse_id = nurse_id
        self.width = width
        self.height = height
        
        # Data storage for graphs
        self.heart_rate_data = deque(maxlen=20)
        self.temperature_data = deque(maxlen=20)
        self.systolic_data = deque(maxlen=20)
        self.diastolic_data = deque(maxlen=20)
        self.time_points = deque(maxlen=20)
        
        # Create canvas
        self.canvas = tk.Canvas(parent, width=width, height=height, bg='white', highlightthickness=1, highlightbackground='#cccccc')
        self.canvas.pack(fill='both', expand=True)
        
        # Current values display
        self.values_frame = ttk.Frame(parent)
        self.values_frame.pack(fill='x', pady=5)
        
        self.setup_graph()
        self.setup_values_display()
        
    def setup_graph(self):
        """Setup the graph areas and labels"""
        # Draw graph background and titles
        self.canvas.create_rectangle(10, 10, self.width-10, self.height-10, outline='#dddddd', fill='#f9f9f9')
        
        # Titles
        self.canvas.create_text(self.width//2, 20, text=f"📊 Live Patient Monitoring - {self.patient_name}", 
                               font=('Arial', 12, 'bold'), fill='darkblue')
        self.canvas.create_text(self.width//2, 40, text=f"Nurse: {self.nurse_id}", 
                               font=('Arial', 9), fill='gray')
        
        # Graph areas
        graph_height = (self.height - 80) // 3
        self.graph1_y = 60
        self.graph2_y = 60 + graph_height + 10
        self.graph3_y = 60 + 2*(graph_height + 10)
        
        # Heart Rate Graph
        self.draw_graph_area("❤️ Heart Rate (BPM)", self.graph1_y, graph_height, 'red', (60, 130))
        
        # Temperature Graph
        self.draw_graph_area("🌡️ Temperature (°F)", self.graph2_y, graph_height, 'blue', (97, 102))
        
        # Blood Pressure Graph
        self.draw_graph_area("💊 Blood Pressure", self.graph3_y, graph_height, 'green', (60, 150))
        
    def draw_graph_area(self, title, y_pos, height, color, y_range):
        """Draw a graph area with title and axes"""
        # Graph background
        self.canvas.create_rectangle(20, y_pos, self.width-20, y_pos + height, outline=color, width=1, fill='white')
        
        # Title
        self.canvas.create_text(100, y_pos + 15, text=title, font=('Arial', 10, 'bold'), fill=color, anchor='w')
        
        # Y-axis labels
        min_val, max_val = y_range
        self.canvas.create_text(40, y_pos + height - 10, text=str(min_val), font=('Arial', 8), fill='gray')
        self.canvas.create_text(40, y_pos + 20, text=str(max_val), font=('Arial', 8), fill='gray')
        
        # Critical threshold lines
        if "Heart Rate" in title:
            threshold_y = y_pos + height - ((100 - min_val) / (max_val - min_val) * (height - 30))
            self.canvas.create_line(50, threshold_y, self.width-30, threshold_y, fill='orange', dash=(2,2), width=1)
        elif "Temperature" in title:
            threshold_y = y_pos + height - ((100 - min_val) / (max_val - min_val) * (height - 30))
            self.canvas.create_line(50, threshold_y, self.width-30, threshold_y, fill='orange', dash=(2,2), width=1)
        elif "Blood Pressure" in title:
            threshold_y = y_pos + height - ((130 - min_val) / (max_val - min_val) * (height - 30))
            self.canvas.create_line(50, threshold_y, self.width-30, threshold_y, fill='orange', dash=(2,2), width=1)
        
    def setup_values_display(self):
        """Setup current values display"""
        for widget in self.values_frame.winfo_children():
            widget.destroy()
            
        # Create value labels
        value_font = ('Arial', 11, 'bold')
        
        self.hr_label = ttk.Label(self.values_frame, text="❤️ Heart Rate: -- BPM", font=value_font, foreground='black')
        self.hr_label.pack(side='left', padx=10)
        
        self.temp_label = ttk.Label(self.values_frame, text="🌡️ Temperature: -- °F", font=value_font, foreground='black')
        self.temp_label.pack(side='left', padx=10)
        
        self.bp_label = ttk.Label(self.values_frame, text="💊 BP: --/-- mmHg", font=value_font, foreground='black')
        self.bp_label.pack(side='left', padx=10)
        
    def update_values(self, hr, temp, systolic, diastolic, alerts):
        """Update the graph with new sensor values"""
        # Add new data points
        current_time = len(self.time_points)
        self.time_points.append(current_time)
        self.heart_rate_data.append(hr)
        self.temperature_data.append(temp)
        self.systolic_data.append(systolic)
        self.diastolic_data.append(diastolic)
        
        # Clear canvas and redraw
        self.canvas.delete("graph")
        self.draw_graph_lines()
        self.update_value_display(hr, temp, systolic, diastolic, alerts)
        
    def draw_graph_lines(self):
        """Draw the graph lines for all sensors"""
        if len(self.time_points) < 2:
            return
            
        # Calculate x positions
        x_start = 50
        x_end = self.width - 30
        x_range = x_end - x_start
        
        # Heart Rate Graph (red)
        self.draw_sensor_line(self.heart_rate_data, self.graph1_y, 40, 'red', (60, 130))
        
        # Temperature Graph (blue)
        self.draw_sensor_line(self.temperature_data, self.graph2_y, 35, 'blue', (97, 102))
        
        # Blood Pressure Graph (green/orange)
        self.draw_sensor_line(self.systolic_data, self.graph3_y, 40, 'green', (60, 150))
        self.draw_sensor_line(self.diastolic_data, self.graph3_y, 40, 'orange', (60, 150))
        
    def draw_sensor_line(self, data, y_base, height, color, y_range):
        """Draw a sensor data line on the graph"""
        if len(data) < 2:
            return
            
        x_start = 50
        x_end = self.width - 30
        x_range = x_end - x_start
        
        points = []
        min_val, max_val = y_range
        
        for i, value in enumerate(data):
            x = x_start + (i / (len(data) - 1)) * x_range if len(data) > 1 else x_start
            y = y_base + height - ((value - min_val) / (max_val - min_val) * height)
            points.extend([x, y])
            
        if len(points) >= 4:
            self.canvas.create_line(points, fill=color, width=2, tags="graph", smooth=True)
            
    def update_value_display(self, hr, temp, systolic, diastolic, alerts):
        """Update the current values display"""
        # Determine colors based on alerts
        hr_color = 'red' if hr > 100 else 'green'
        temp_color = 'red' if temp > 100 else 'green'
        bp_color = 'red' if systolic > 130 else 'green'
        
        # Update labels with colors
        self.hr_label.config(text=f"❤️ Heart Rate: {hr} BPM", foreground=hr_color)
        self.temp_label.config(text=f"🌡️ Temperature: {temp}°F", foreground=temp_color)
        self.bp_label.config(text=f"💊 BP: {systolic}/{diastolic} mmHg", foreground=bp_color)
        
        # Show alert status
        if alerts:
            status_text = "🚨 " + " | ".join(alerts)
            self.canvas.create_text(self.width//2, self.height-20, text=status_text, 
                                  font=('Arial', 10, 'bold'), fill='red', tags="graph")
        else:
            self.canvas.create_text(self.width//2, self.height-20, text="✅ All Vitals Normal", 
                                  font=('Arial', 10, 'bold'), fill='green', tags="graph")