import psutil
import time
import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.animation as animation
import threading
from collections import deque
import os
import json
import random
from datetime import datetime
import math

class ProcessMonitor:
    def __init__(self, root):
        self.root = root
        self.root.title("Hospital OS - Enhanced Process Monitor")
        self.root.geometry("1400x900")
        self.root.configure(bg='#f5f5f5')
        
        # Track if window is alive
        self.window_alive = True
        
        # Bind to window close event
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        
        # Apply modern theme
        self.setup_styles()
        
        self.selected_process = None
        self.monitoring = False
        
        # Enhanced data storage
        self.cpu_data = deque(maxlen=100)
        self.memory_data = deque(maxlen=100)
        self.timestamps = deque(maxlen=100)
        self.process_history = {}
        
        # Track processes
        self.hospital_processes = {}
        self.patient_processes = {}
        self.role_processes = {}
        
        # System metrics
        self.system_cpu = deque(maxlen=50)
        self.system_memory = deque(maxlen=50)
        
        # Thread control
        self.auto_refresh_thread = None
        self.stop_refresh = False
        
        self.setup_ui()
        self.setup_enhanced_graphs()  # Initialize enhanced graphs
        self.start_system_monitoring()
        
    def on_close(self):
        """Handle window close event"""
        self.window_alive = False
        self.stop_refresh = True
        self.stop_monitoring()
        
        # Stop any running animations
        if hasattr(self, 'ani'):
            self.ani.event_source.stop()
            
        self.root.destroy()
        
    def setup_styles(self):
        """Setup modern styling"""
        style = ttk.Style()
        style.theme_use('clam')
        
    def setup_enhanced_graphs(self):
        """Initialize enhanced graph settings"""
        # Set figure background
        self.fig.patch.set_facecolor('#FFFFFF')
        
        # Remove emojis from titles to fix font warnings
        plt.rcParams['font.family'] = 'DejaVu Sans'
        
    def get_running_hospital_processes(self):
        """Get actual running Hospital OS Python processes with enhanced metrics"""
        hospital_procs = {}
        
        try:
            current_pid = os.getpid()
            
            for proc in psutil.process_iter(['pid', 'name', 'cmdline', 'status', 'cpu_percent', 'memory_percent', 'create_time']):
                try:
                    if proc.info['cmdline']:
                        cmdline = ' '.join(proc.info['cmdline']).lower()
                        
                        # Check if it's our Hospital OS process
                        is_hospital_process = any([
                            'hospital' in cmdline,
                            'main.py' in cmdline,
                            'hospital_os.py' in cmdline,
                            any(role in cmdline for role in ['receptionist', 'doctor', 'nurse', 'pharmacist']),
                            proc.pid == current_pid
                        ])
                        
                        if is_hospital_process:
                            # Get enhanced real-time metrics
                            with proc.oneshot():
                                cpu = proc.cpu_percent()
                                memory = proc.memory_percent()
                                memory_mb = proc.memory_info().rss / 1024 / 1024
                                threads = proc.num_threads()
                                create_time = datetime.fromtimestamp(proc.create_time())
                                
                            hospital_procs[proc.pid] = {
                                'process': proc,
                                'name': self.get_friendly_name(proc),
                                'cpu': cpu,
                                'memory': memory,
                                'memory_mb': memory_mb,
                                'threads': threads,
                                'create_time': create_time,
                                'status': proc.status(),
                                'type': 'real',
                                'last_seen': time.time()
                            }
                            
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                    continue
                    
        except Exception as e:
            print(f"Error getting hospital processes: {e}")
            
        return hospital_procs
    
    def get_friendly_name(self, proc):
        """Get friendly name for process with icons"""
        try:
            cmdline = ' '.join(proc.info['cmdline'] or [])
            cmdline_lower = cmdline.lower()
            
            name_mapping = {
                'receptionist': "Receptionist Module",
                'doctor': "Doctor Module", 
                'nurse': "Nurse Module",
                'pharmacist': "Pharmacist Module",
                'hospital_os': "Hospital OS Core",
                'main.py': "Hospital OS Main",
                'process_monitor': "Process Monitor"
            }
            
            for key, friendly_name in name_mapping.items():
                if key in cmdline_lower:
                    return friendly_name
                    
            return f"Python {proc.info['name']}"
                
        except:
            return f"Unknown {proc.info['name']}"
    
    def create_simulated_patient_processes(self):
        """Create enhanced simulated patient processes"""
        patient_procs = {}
        
        try:
            patients = self.read_patient_data()
            
            for i, patient in enumerate(patients[:8]):
                patient_name = patient.get('name', f'Patient_{i+1}')
                patient_id = patient.get('id', f'P{i+1:03d}')
                
                # Create simulated process data
                pid = 5000 + i
                
                # Base metrics with condition-based variations
                condition = patient.get('condition', 'stable').lower()
                base_cpu = self.get_condition_cpu_base(condition)
                base_memory = self.get_condition_memory_base(condition)
                
                patient_procs[pid] = {
                    'pid': pid,
                    'name': f"Patient: {patient_name}",
                    'cpu': base_cpu + random.uniform(-0.2, 0.2),
                    'memory': base_memory + random.uniform(-0.5, 0.5),
                    'memory_mb': 50 + (i * 5) + random.uniform(-2, 2),
                    'threads': random.randint(1, 3),
                    'type': 'simulated_patient',
                    'patient_info': patient,
                    'status': 'active',
                    'create_time': datetime.fromtimestamp(time.time() - (i * 300)),
                    'condition': condition,
                    'priority': self.get_condition_priority(condition)
                }
                
        except Exception as e:
            print(f"Error creating patient processes: {e}")
            
        return patient_procs
    
    def get_condition_cpu_base(self, condition):
        """Get CPU base based on patient condition"""
        condition_bases = {
            'critical': 3.5,
            'serious': 2.5,
            'stable': 1.5,
            'recovering': 1.0
        }
        return condition_bases.get(condition, 1.5)
    
    def get_condition_memory_base(self, condition):
        """Get memory base based on patient condition"""
        condition_bases = {
            'critical': 4.5,
            'serious': 3.5,
            'stable': 2.5,
            'recovering': 2.0
        }
        return condition_bases.get(condition, 2.5)
    
    def get_condition_priority(self, condition):
        """Get process priority based on condition"""
        priority_map = {
            'critical': 'High',
            'serious': 'Medium-High',
            'stable': 'Medium',
            'recovering': 'Low'
        }
        return priority_map.get(condition, 'Medium')
    
    def create_simulated_role_processes(self):
        """Create enhanced simulated role processes"""
        role_procs = {}
        
        roles = [
            {"pid": 6001, "name": "Receptionist", "base_cpu": 1.5, "base_memory": 35.0, "threads": 4},
            {"pid": 6002, "name": "Doctor", "base_cpu": 2.5, "base_memory": 45.0, "threads": 6},
            {"pid": 6003, "name": "Nurse", "base_cpu": 1.8, "base_memory": 38.0, "threads": 5},
            {"pid": 6004, "name": "Pharmacist", "base_cpu": 2.0, "base_memory": 42.0, "threads": 4},
            {"pid": 6000, "name": "OS Kernel", "base_cpu": 3.0, "base_memory": 55.0, "threads": 8},
        ]
        
        for role in roles:
            role_procs[role["pid"]] = {
                'pid': role["pid"],
                'name': role["name"],
                'cpu': role["base_cpu"] + random.uniform(-0.3, 0.3),
                'memory': role["base_memory"] + random.uniform(-1.5, 1.5),
                'memory_mb': role["base_memory"] * 1.5 + random.uniform(-5, 5),
                'threads': role["threads"],
                'type': 'simulated_role',
                'status': 'running',
                'create_time': datetime.fromtimestamp(time.time() - 1800),
                'priority': 'High' if role["pid"] == 6000 else 'Medium'
            }
            
        return role_procs
    
    def read_patient_data(self):
        """Read patient data from JSON"""
        try:
            patient_file = os.path.join('data', 'patients.json')
            if os.path.exists(patient_file):
                with open(patient_file, 'r') as f:
                    data = json.load(f)
                    return data.get('patients', [])
        except Exception as e:
            print(f"Error reading patient data: {e}")
        return []
    
    def update_process_metrics(self):
        """Update metrics for all processes with realistic variations"""
        # Update real processes
        real_procs = self.get_running_hospital_processes()
        self.hospital_processes.update(real_procs)
        
        # Update simulated processes with realistic variations
        for pid, proc in list(self.patient_processes.items()):
            if proc['type'] == 'simulated_patient':
                condition_factor = {
                    'critical': 0.4,
                    'serious': 0.3,
                    'stable': 0.2,
                    'recovering': 0.1
                }.get(proc.get('condition', 'stable'), 0.2)
                
                proc['cpu'] = max(0.1, proc['cpu'] + random.uniform(-0.2 * condition_factor, 0.3 * condition_factor))
                proc['memory'] = max(0.5, proc['memory'] + random.uniform(-0.1 * condition_factor, 0.2 * condition_factor))
    
    def setup_ui(self):
        # Main container
        main_container = ttk.Frame(self.root)
        main_container.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        # Header
        self.setup_header(main_container)
        
        # Content area
        content_frame = ttk.Frame(main_container)
        content_frame.pack(fill=tk.BOTH, expand=True, pady=(10, 0))
        
        # Left panel - Process list
        self.setup_process_list_panel(content_frame)
        
        # Right panel - Details and graphs
        self.setup_details_panel(content_frame)
        
        # Initial process list refresh
        self.safe_refresh_process_list()
        
        # Start auto-refresh thread
        self.start_auto_refresh()
    
    def setup_header(self, parent):
        """Setup header with system overview"""
        header_frame = ttk.Frame(parent)
        header_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Title
        title_label = ttk.Label(header_frame, text="Hospital OS - Enhanced Process Monitor", 
                               font=('Arial', 16, 'bold'))
        title_label.pack(pady=10)
    
    def setup_process_list_panel(self, parent):
        """Setup the process list panel"""
        left_frame = ttk.LabelFrame(parent, text="Running Processes", padding=15)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, padx=(0, 10))
        
        # Filter frame
        filter_frame = ttk.Frame(left_frame)
        filter_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(filter_frame, text="Filter:").pack(side=tk.LEFT)
        self.filter_var = tk.StringVar(value="All")
        filter_combo = ttk.Combobox(filter_frame, textvariable=self.filter_var, 
                                  values=["All", "Real", "Simulated", "Patients", "Roles"], 
                                  state="readonly", width=12)
        filter_combo.pack(side=tk.LEFT, padx=(5, 0))
        filter_combo.bind('<<ComboboxSelected>>', self.apply_filter)
        
        # Process treeview
        tree_frame = ttk.Frame(left_frame)
        tree_frame.pack(fill=tk.BOTH, expand=True)
        
        columns = ('PID', 'Name', 'CPU%', 'Memory%', 'Type', 'Status')
        self.process_tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=15)
        
        # Configure columns
        column_widths = {'PID': 80, 'Name': 200, 'CPU%': 80, 'Memory%': 80, 'Type': 100, 'Status': 100}
        for col in columns:
            self.process_tree.heading(col, text=col)
            self.process_tree.column(col, width=column_widths.get(col, 100))
        
        # Scrollbar for treeview
        tree_scroll = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.process_tree.yview)
        self.process_tree.configure(yscrollcommand=tree_scroll.set)
        
        self.process_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        tree_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Bind selection event
        self.process_tree.bind('<<TreeviewSelect>>', self.on_tree_select)
        
        # Control buttons
        btn_frame = ttk.Frame(left_frame)
        btn_frame.pack(fill=tk.X, pady=(10, 0))
        
        buttons = [
            ("Refresh", self.safe_refresh_process_list),
            ("Monitor", self.start_monitoring),
            ("Stop", self.stop_monitoring),
            ("Details", self.show_detailed_view),
        ]
        
        for text, command in buttons:
            btn = ttk.Button(btn_frame, text=text, command=command)
            btn.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
    
    def setup_details_panel(self, parent):
        """Setup the details and graphs panel"""
        right_frame = ttk.Frame(parent)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Process details card
        details_card = ttk.LabelFrame(right_frame, text="Process Details", padding=15)
        details_card.pack(fill=tk.X, pady=(0, 10))
        
        # Details text
        details_container = ttk.Frame(details_card)
        details_container.pack(fill=tk.BOTH, expand=True)
        
        self.details_text = tk.Text(details_container, height=12, width=60, font=('Consolas', 9), 
                                   wrap=tk.WORD, bg='#fafafa')
        details_scroll = ttk.Scrollbar(details_container, command=self.details_text.yview)
        self.details_text.configure(yscrollcommand=details_scroll.set)
        
        self.details_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        details_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Graphs frame
        graphs_card = ttk.LabelFrame(right_frame, text="Real-time Performance Metrics", padding=15)
        graphs_card.pack(fill=tk.BOTH, expand=True)
        
        # Create matplotlib figure
        self.fig = plt.Figure(figsize=(10, 8), dpi=100)
        self.ax1 = self.fig.add_subplot(211)  # CPU
        self.ax2 = self.fig.add_subplot(212)  # Memory
        
        self.fig.tight_layout(pad=4.0)
        
        # Embed matplotlib figure
        self.canvas = FigureCanvasTkAgg(self.fig, master=graphs_card)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
    
    def apply_filter(self, event=None):
        """Apply filter to process list"""
        self.safe_refresh_process_list()
    
    def on_tree_select(self, event):
        """Handle treeview selection"""
        selection = self.process_tree.selection()
        if selection:
            item = self.process_tree.item(selection[0])
            pid = int(item['values'][0])
            self.select_process_by_pid(pid)
    
    def select_process_by_pid(self, pid):
        """Select process by PID"""
        self.selected_process = None
        
        # Check in all process dictionaries
        for proc_dict in [self.hospital_processes, self.patient_processes, self.role_processes]:
            if pid in proc_dict:
                self.selected_process = proc_dict[pid]
                break
        
        if self.selected_process:
            self.update_process_details()
    
    def safe_refresh_process_list(self):
        """Safely refresh process list - can be called from threads"""
        if self.window_alive:
            try:
                self.root.after(0, self.refresh_process_list)
            except Exception as e:
                print(f"Safe refresh error: {e}")
    
    def refresh_process_list(self):
        """Refresh the process list with filtering and searching"""
        # Check if window still exists
        if not self.window_alive or not self.process_tree.winfo_exists():
            return
            
        try:
            # Clear existing data
            for item in self.process_tree.get_children():
                self.process_tree.delete(item)
            
            # Update all process metrics
            self.update_process_metrics()
            
            # Get simulated processes
            self.patient_processes = self.create_simulated_patient_processes()
            self.role_processes = self.create_simulated_role_processes()
            
            # Combine all processes
            all_processes = {}
            all_processes.update(self.hospital_processes)
            all_processes.update(self.patient_processes)
            all_processes.update(self.role_processes)
            
            # Apply filters
            filter_type = self.filter_var.get()
            
            filtered_processes = {}
            for pid, proc in all_processes.items():
                # Apply type filter
                if filter_type != "All":
                    type_map = {
                        "Real": "real",
                        "Simulated": lambda p: p['type'].startswith('simulated'),
                        "Patients": "simulated_patient", 
                        "Roles": "simulated_role"
                    }
                    
                    filter_value = type_map[filter_type]
                    if callable(filter_value):
                        if not filter_value(proc):
                            continue
                    elif proc['type'] != filter_value:
                        continue
                
                filtered_processes[pid] = proc
            
            # Add to treeview with sorting
            sorted_pids = sorted(filtered_processes.keys(), 
                               key=lambda pid: filtered_processes[pid]['cpu'], reverse=True)
            
            for pid in sorted_pids:
                proc = filtered_processes[pid]
                values = (
                    pid,
                    proc['name'],
                    f"{proc['cpu']:.1f}%",
                    f"{proc['memory']:.1f}%",
                    proc['type'].replace('_', ' ').title(),
                    proc.get('status', 'running')
                )
                self.process_tree.insert('', tk.END, values=values)
            
        except Exception as e:
            print(f"Error refreshing process list: {e}")
    
    def start_system_monitoring(self):
        """Start system-wide monitoring"""
        def monitor_system():
            while not self.stop_refresh:
                try:
                    time.sleep(2)
                except Exception as e:
                    if not self.stop_refresh:
                        print(f"System monitoring error: {e}")
                    time.sleep(5)
        
        thread = threading.Thread(target=monitor_system, daemon=True)
        thread.start()
    
    def update_process_details(self):
        """Update process details with enhanced information"""
        if not self.selected_process or not self.window_alive:
            return
            
        try:
            proc = self.selected_process
            details = f"{'='*70}\n"
            details += f"HOSPITAL OS - PROCESS DETAILS\n"
            details += f"{'='*70}\n\n"
            
            # Basic Information
            details += f"BASIC INFORMATION:\n"
            details += f"  • PID: {proc.get('pid', 'N/A')}\n"
            details += f"  • Name: {proc.get('name', 'Unknown')}\n"
            details += f"  • Type: {proc.get('type', 'Unknown').replace('_', ' ').title()}\n"
            details += f"  • Status: {proc.get('status', 'running').title()}\n"
            details += f"  • Priority: {proc.get('priority', 'Normal')}\n"
            
            # Performance Metrics
            details += f"\nPERFORMANCE METRICS:\n"
            details += f"  • CPU Usage: {proc.get('cpu', 0):.2f}%\n"
            details += f"  • Memory Usage: {proc.get('memory', 0):.2f}%\n"
            details += f"  • Memory (MB): {proc.get('memory_mb', 0):.1f} MB\n"
            details += f"  • Threads: {proc.get('threads', 'N/A')}\n"
            
            self.details_text.delete(1.0, tk.END)
            self.details_text.insert(1.0, details)
            self.details_text.config(state=tk.DISABLED)
                
        except Exception as e:
            if self.window_alive:
                self.details_text.delete(1.0, tk.END)
                self.details_text.insert(1.0, f"Error getting process details: {str(e)}")
    
    def start_monitoring(self):
        """Start real-time monitoring of selected process"""
        if not self.selected_process:
            messagebox.showwarning("Warning", "Please select a process first")
            return
            
        self.monitoring = True
        self.cpu_data.clear()
        self.memory_data.clear()
        self.timestamps.clear()
        
        # Start animation
        self.ani = animation.FuncAnimation(
            self.fig, self.update_graphs, interval=1000, cache_frame_data=False, blit=False
        )
        
        self.canvas.draw()
        
    def stop_monitoring(self):
        """Stop real-time monitoring"""
        self.monitoring = False
        if hasattr(self, 'ani'):
            self.ani.event_source.stop()
    
    def update_graphs(self, frame):
        """Update the graphs with enhanced real-time data"""
        if not self.monitoring or not self.selected_process or not self.window_alive:
            return
            
        try:
            # Update metrics with realistic variations for simulation
            if self.selected_process['type'] != 'real':
                variation_params = {
                    'simulated_patient': (0.3, 0.2),
                    'simulated_role': (0.2, 0.15)
                }
                
                cpu_var, mem_var = variation_params.get(self.selected_process['type'], (0.1, 0.1))
                
                self.selected_process['cpu'] = max(0.1, self.selected_process.get('cpu', 0) + random.uniform(-cpu_var, cpu_var))
                self.selected_process['memory'] = max(0.1, self.selected_process.get('memory', 0) + random.uniform(-mem_var, mem_var))
            
            # Get current metrics
            cpu_percent = self.selected_process.get('cpu', 0)
            memory_percent = self.selected_process.get('memory', 0)
            
            # Add to data queues
            self.cpu_data.append(cpu_percent)
            self.memory_data.append(memory_percent)
            self.timestamps.append(time.time())
            
            # Update graphs
            self.update_cpu_graph()
            self.update_memory_graph()
            
            self.canvas.draw()
            self.update_process_details()
            
        except Exception as e:
            print(f"Graph update error: {e}")
            self.stop_monitoring()
    
    def update_cpu_graph(self):
        """Update CPU graph with professional visuals"""
        self.ax1.clear()
        
        if self.timestamps and self.cpu_data:
            time_axis = [t - self.timestamps[0] for t in self.timestamps]
            
            # Create smooth gradient fill
            gradient = self.ax1.fill_between(time_axis, self.cpu_data, alpha=0.4, color='#2E86AB', label='CPU Usage')
            
            # Plot main line with better styling
            line = self.ax1.plot(time_axis, self.cpu_data, color='#1B5E7F', linewidth=2.5, alpha=0.9, marker='o', markersize=3, markevery=5)
            
            # Add dynamic threshold lines
            current_cpu = self.cpu_data[-1] if self.cpu_data else 0
            threshold_color = '#FF6B6B' if current_cpu > 80 else '#FFA726' if current_cpu > 60 else '#4CAF50'
            
            self.ax1.axhline(y=80, color='#FF6B6B', linestyle='--', alpha=0.8, linewidth=1.5, label='Critical (80%)')
            self.ax1.axhline(y=60, color='#FFA726', linestyle='--', alpha=0.7, linewidth=1.2, label='Warning (60%)')
            self.ax1.axhline(y=30, color='#4CAF50', linestyle='--', alpha=0.6, linewidth=1, label='Optimal (30%)')
            
            # Add current value annotation
            if time_axis and self.cpu_data:
                self.ax1.annotate(f'{current_cpu:.1f}%', 
                                xy=(time_axis[-1], current_cpu),
                                xytext=(10, 10), textcoords='offset points',
                                bbox=dict(boxstyle='round,pad=0.3', facecolor=threshold_color, alpha=0.8),
                                fontsize=10, fontweight='bold', color='white')
        
        # Enhanced styling
        self.ax1.set_title(f'CPU Usage - {self.selected_process.get("name", "Unknown")}', 
                          fontsize=14, fontweight='bold', pad=15, color='#2C3E50')
        self.ax1.set_ylabel('CPU Usage (%)', fontsize=11, fontweight='bold', color='#34495E')
        self.ax1.set_xlabel('Time (seconds)', fontsize=11, fontweight='bold', color='#34495E')
        
        # Professional grid and background
        self.ax1.grid(True, alpha=0.3, linestyle='-', linewidth=0.5)
        self.ax1.set_facecolor('#F8F9FA')
        self.ax1.spines['top'].set_visible(False)
        self.ax1.spines['right'].set_visible(False)
        self.ax1.spines['left'].set_color('#BDC3C7')
        self.ax1.spines['bottom'].set_color('#BDC3C7')
        
        # Enhanced legend
        self.ax1.legend(loc='upper right', framealpha=0.9, fancybox=True, shadow=True)
        
        # Dynamic Y-axis limits
        if self.cpu_data:
            y_max = max(max(self.cpu_data) * 1.1, 20)
            self.ax1.set_ylim(0, min(y_max, 100))
        else:
            self.ax1.set_ylim(0, 100)
            
        # Professional ticks
        self.ax1.tick_params(axis='both', which='major', labelsize=9)
    
    def update_memory_graph(self):
        """Update Memory graph with professional visuals"""
        self.ax2.clear()
        
        if self.timestamps and self.memory_data:
            time_axis = [t - self.timestamps[0] for t in self.timestamps]
            
            # Create smooth gradient fill with different color
            gradient = self.ax2.fill_between(time_axis, self.memory_data, alpha=0.4, color='#A23B72', label='Memory Usage')
            
            # Plot main line with better styling
            line = self.ax2.plot(time_axis, self.memory_data, color='#7A2C5E', linewidth=2.5, alpha=0.9, marker='s', markersize=3, markevery=5)
            
            # Add dynamic threshold lines
            current_memory = self.memory_data[-1] if self.memory_data else 0
            threshold_color = '#FF6B6B' if current_memory > 80 else '#FFA726' if current_memory > 60 else '#4CAF50'
            
            self.ax2.axhline(y=80, color='#FF6B6B', linestyle='--', alpha=0.8, linewidth=1.5, label='Critical (80%)')
            self.ax2.axhline(y=60, color='#FFA726', linestyle='--', alpha=0.7, linewidth=1.2, label='Warning (60%)')
            self.ax2.axhline(y=30, color='#4CAF50', linestyle='--', alpha=0.6, linewidth=1, label='Optimal (30%)')
            
            # Add current value annotation
            if time_axis and self.memory_data:
                self.ax2.annotate(f'{current_memory:.1f}%', 
                                xy=(time_axis[-1], current_memory),
                                xytext=(10, 10), textcoords='offset points',
                                bbox=dict(boxstyle='round,pad=0.3', facecolor=threshold_color, alpha=0.8),
                                fontsize=10, fontweight='bold', color='white')
        
        # Enhanced styling
        self.ax2.set_title(f'Memory Usage - {self.selected_process.get("name", "Unknown")}', 
                          fontsize=14, fontweight='bold', pad=15, color='#2C3E50')
        self.ax2.set_ylabel('Memory Usage (%)', fontsize=11, fontweight='bold', color='#34495E')
        self.ax2.set_xlabel('Time (seconds)', fontsize=11, fontweight='bold', color='#34495E')
        
        # Professional grid and background
        self.ax2.grid(True, alpha=0.3, linestyle='-', linewidth=0.5)
        self.ax2.set_facecolor('#F8F9FA')
        self.ax2.spines['top'].set_visible(False)
        self.ax2.spines['right'].set_visible(False)
        self.ax2.spines['left'].set_color('#BDC3C7')
        self.ax2.spines['bottom'].set_color('#BDC3C7')
        
        # Enhanced legend
        self.ax2.legend(loc='upper right', framealpha=0.9, fancybox=True, shadow=True)
        
        # Dynamic Y-axis limits
        if self.memory_data:
            y_max = max(max(self.memory_data) * 1.1, 20)
            self.ax2.set_ylim(0, min(y_max, 100))
        else:
            self.ax2.set_ylim(0, 100)
            
        # Professional ticks
        self.ax2.tick_params(axis='both', which='major', labelsize=9)
    
    def show_detailed_view(self):
        """Show detailed process view in new window"""
        if not self.selected_process:
            messagebox.showwarning("Warning", "Please select a process first")
            return
            
        # Create detailed view window
        detail_win = tk.Toplevel(self.root)
        detail_win.title(f"Detailed View - {self.selected_process.get('name', 'Unknown')}")
        detail_win.geometry("600x500")
        
        text_widget = tk.Text(detail_win, wrap=tk.WORD, font=('Consolas', 10))
        scrollbar = ttk.Scrollbar(detail_win, command=text_widget.yview)
        text_widget.configure(yscrollcommand=scrollbar.set)
        
        detailed_info = self.get_comprehensive_process_info()
        text_widget.insert(1.0, detailed_info)
        text_widget.config(state=tk.DISABLED)
        
        text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y, pady=10)
    
    def get_comprehensive_process_info(self):
        """Get comprehensive process information for detailed view"""
        proc = self.selected_process
        info = f"COMPREHENSIVE PROCESS ANALYSIS\n"
        info += "="*50 + "\n\n"
        
        if proc['type'] == 'real':
            info += "REAL PROCESS ANALYSIS:\n"
            info += "• This is an actual running Python process\n"
            info += "• Metrics are collected directly from system\n"
        elif proc['type'] == 'simulated_patient':
            info += "SIMULATED PATIENT PROCESS:\n"
            info += "• Represents patient monitoring in hospital system\n"
            info += "• Metrics simulate resource usage patterns\n"
        
        info += f"\nPERFORMANCE ANALYSIS:\n"
        cpu = proc.get('cpu', 0)
        memory = proc.get('memory', 0)
        
        info += f"• CPU Usage: {cpu:.1f}% - {self.get_performance_level(cpu, 'cpu')}\n"
        info += f"• Memory Usage: {memory:.1f}% - {self.get_performance_level(memory, 'memory')}\n"
        
        return info
    
    def get_performance_level(self, value, metric_type):
        """Get performance level description"""
        if metric_type == 'cpu':
            if value < 30: return "Low"
            elif value < 60: return "Normal" 
            elif value < 80: return "High"
            else: return "Critical"
        else:
            if value < 40: return "Low"
            elif value < 70: return "Normal"
            elif value < 85: return "High"
            else: return "Critical"
    
    def start_auto_refresh(self):
        """Start auto-refresh thread with proper error handling"""
        def auto_refresh_loop():
            while not self.stop_refresh:
                try:
                    if self.window_alive:
                        self.safe_refresh_process_list()
                    time.sleep(3)
                except Exception as e:
                    if not self.stop_refresh:
                        print(f"Auto-refresh error: {e}")
                    time.sleep(5)
                
        self.auto_refresh_thread = threading.Thread(target=auto_refresh_loop, daemon=True)
        self.auto_refresh_thread.start()

def start_process_monitor():
    """Start the enhanced process monitor GUI"""
    root = tk.Tk()
    app = ProcessMonitor(root)
    root.mainloop()

if __name__ == "__main__":
    start_process_monitor()