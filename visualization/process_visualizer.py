def setup_process_tab(self):
    """Setup process status visualization"""
    # Create notebook for process views
    process_notebook = ttk.Notebook(self.process_tab)
    process_notebook.pack(fill='both', expand=True, padx=5, pady=5)
    
    # Tab 1: Visual View
    visual_frame = ttk.Frame(process_notebook)
    self.setup_visual_view(visual_frame)
    
    # Tab 2: List View  
    list_frame = ttk.Frame(process_notebook)
    self.setup_list_view(list_frame)
    
    process_notebook.add(visual_frame, text="Visual Process View")
    process_notebook.add(list_frame, text="Process List")
    
def setup_visual_view(self, parent):
    """Setup visual process visualization"""
    try:
        from visualization.process_visualizer import ProcessVisualizer
        self.process_viz = ProcessVisualizer(parent, self.sync_manager)
    except ImportError as e:
        # Fallback
        label = ttk.Label(parent, text="Visual process view not available", 
                         font=('Arial', 12))
        label.pack(pady=50)
        
def setup_list_view(self, parent):
    """Setup process list view"""
    # Process list
    self.process_tree = ttk.Treeview(parent, 
                                    columns=('ID', 'Name', 'Type', 'Status', 'Duration'), 
                                    show='headings')
    self.process_tree.heading('ID', text='ID')
    self.process_tree.heading('Name', text='Process Name')
    self.process_tree.heading('Type', text='Type')
    self.process_tree.heading('Status', text='Status')
    self.process_tree.heading('Duration', text='Duration')
    
    self.process_tree.column('ID', width=50)
    self.process_tree.column('Name', width=150)
    self.process_tree.column('Type', width=100)
    self.process_tree.column('Status', width=100)
    self.process_tree.column('Duration', width=100)
    
    self.process_tree.pack(fill='both', expand=True, padx=5, pady=5)
    
    # Refresh button
    ttk.Button(parent, text="Refresh Process List", 
              command=self.refresh_process_list).pack(pady=5)

import tkinter as tk
from tkinter import ttk
import time
import random

class ProcessVisualizer:
    def __init__(self, parent, sync_manager):
        self.parent = parent
        self.sync_manager = sync_manager
        self.canvas = tk.Canvas(parent, width=700, height=500, bg='white')
        self.canvas.pack(pady=10)
        
        self.process_icons = {}
        self.setup_visualization()
        self.start_animation()
        
    def setup_visualization(self):
        """Setup the process visualization"""
        # Title
        self.canvas.create_text(350, 20, text="🖥️ LIVE PROCESS VISUALIZATION", 
                               font=('Arial', 16, 'bold'), fill='darkblue')
        
        # CPU Area
        self.canvas.create_rectangle(200, 50, 500, 150, outline='blue', width=2)
        self.canvas.create_text(350, 70, text="CPU - PROCESSOR", 
                               font=('Arial', 12, 'bold'), fill='blue')
        
        # Memory Area
        self.canvas.create_rectangle(50, 200, 650, 400, outline='green', width=2)
        self.canvas.create_text(350, 220, text="SHARED MEMORY - PATIENT DATA", 
                               font=('Arial', 12, 'bold'), fill='green')
        
        # Queue Area  
        self.canvas.create_rectangle(50, 420, 650, 480, outline='orange', width=2)
        self.canvas.create_text(350, 435, text="PROCESS SCHEDULING QUEUE (FIFO)", 
                               font=('Arial', 10, 'bold'), fill='orange')
        
    def start_animation(self):
        """Start process animation"""
        self.update_visualization()
        
    def update_visualization(self):
        """Update the process visualization"""
        self.canvas.delete("dynamic")
        
        status = self.sync_manager.get_sync_status()
        active_processes = status['active_processes']
        
        # Draw CPU processes (max 2 running)
        self.draw_cpu_processes(active_processes)
        
        # Draw memory access
        self.draw_memory_access(active_processes)
        
        # Draw process queue
        self.draw_process_queue()
        
        # Draw synchronization primitives
        self.draw_sync_primitives(status)
        
        self.parent.after(2000, self.update_visualization)
        
    def draw_cpu_processes(self, active_processes):
        """Draw processes in CPU"""
        running_processes = [p for p, info in active_processes.items() 
                           if info.get('status') == 'running'][:2]  # Max 2 CPUs
        
        for i, process in enumerate(running_processes):
            x = 250 + (i * 150)
            y = 100
            
            # Animate process in CPU
            self.canvas.create_oval(x-20, y-20, x+20, y+20, fill='lightblue', 
                                  outline='blue', width=2, tags="dynamic")
            self.canvas.create_text(x, y, text=process[:3], font=('Arial', 8, 'bold'), 
                                  tags="dynamic")
            self.canvas.create_text(x, y+30, text="RUNNING", font=('Arial', 8), 
                                  fill='green', tags="dynamic")
            
    def draw_memory_access(self, active_processes):
        """Draw processes accessing memory"""
        memory_processes = list(active_processes.keys())[:6]  # Max 6 in memory
        
        for i, process in enumerate(memory_processes):
            row = i // 3
            col = i % 3
            x = 150 + (col * 200)
            y = 270 + (row * 80)
            
            # Process accessing memory
            color = self.get_process_color(process)
            self.canvas.create_rectangle(x-30, y-15, x+30, y+15, fill=color, 
                                       outline='black', width=1, tags="dynamic")
            self.canvas.create_text(x, y, text=process[:8], font=('Arial', 7), 
                                  tags="dynamic")
            
            # Draw connection to memory
            self.canvas.create_line(x, y-15, x, 250, fill='gray', 
                                  dash=(2,2), tags="dynamic")
            
    def draw_process_queue(self):
        """Draw process scheduling queue"""
        queue = list(self.sync_manager.process_queue)[:8]  # Show first 8
        
        for i, process in enumerate(queue):
            x = 80 + (i * 70)
            y = 450
            
            self.canvas.create_rectangle(x-25, y-10, x+25, y+10, fill='yellow', 
                                       outline='orange', width=1, tags="dynamic")
            self.canvas.create_text(x, y, text=process['name'][:4], font=('Arial', 6), 
                                  tags="dynamic")
            
    def draw_sync_primitives(self, status):
        """Draw synchronization primitives status"""
        # Mutex status
        mutex_color = 'red' if status['patient_mutex_locked'] else 'green'
        self.canvas.create_text(100, 50, text=f"MUTEX: {'🔒' if status['patient_mutex_locked'] else '🔓'}", 
                               font=('Arial', 10, 'bold'), fill=mutex_color, tags="dynamic")
        
        # Semaphore status
        semaphore_value = status['nurse_semaphore_value']
        semaphore_text = f"SEMAPHORE: {semaphore_value}/2"
        self.canvas.create_text(100, 80, text=semaphore_text, font=('Arial', 10, 'bold'), 
                               fill='blue', tags="dynamic")
        
        # Process count
        self.canvas.create_text(600, 50, text=f"PROCESSES: {len(status['active_processes'])}", 
                               font=('Arial', 10, 'bold'), fill='purple', tags="dynamic")
        
    def get_process_color(self, process_name):
        """Get color based on process type"""
        colors = {
            'Receptionist': '#90EE90',  # Light green
            'Doctor': '#87CEEB',        # Light blue  
            'Nurse': '#FFB6C1',         # Light pink
            'Pharmacist': '#DDA0DD',    # Plum
            'Patient': '#F0E68C'        # Khaki
        }
        
        for key, color in colors.items():
            if key.lower() in process_name.lower():
                return color
        return '#D3D3D3'  # Light gray
    
    