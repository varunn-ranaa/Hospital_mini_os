import tkinter as tk
from tkinter import ttk
import random
import time
from collections import deque
import math

class SensorGraph:
    def __init__(self, parent, patient_name, nurse_id, sync_manager, patient_id, width=700, height=400):
        self.parent = parent
        self.patient_name = patient_name
        self.nurse_id = nurse_id
        self.sync_manager = sync_manager
        self.patient_id = patient_id
        self.width = width
        self.height = height
        
        # Data storage for graphs
        self.heart_rate_data = deque(maxlen=20)
        self.temperature_data = deque(maxlen=20)
        self.systolic_data = deque(maxlen=20)
        self.diastolic_data = deque(maxlen=20)
        self.time_points = deque(maxlen=20)
        
        # Patient-specific random seed for consistent data across nurses
        self.random_seed = patient_id  # Same patient ID = same random data
        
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
        
        # Get monitoring status
        monitoring_status = self.sync_manager.get_patient_monitoring_status(self.patient_id)
        other_nurses = [n for n in monitoring_status['monitoring_nurses'] if n != self.nurse_id]
        
        # Titles
        self.canvas.create_text(self.width//2, 20, text=f"📊 Live Patient Monitoring - {self.patient_name}", 
                               font=('Arial', 12, 'bold'), fill='darkblue')
        
        if other_nurses:
            monitoring_text = f"👥 Multiple Monitoring: {self.nurse_id} + {len(other_nurses)} other(s)"
            color = 'blue'
        else:
            monitoring_text = f"👤 Single Monitoring: {self.nurse_id}"
            color = 'green'
        
        self.canvas.create_text(self.width//2, 40, text=monitoring_text, 
                               font=('Arial', 9, 'bold'), fill=color)
        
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
        
    def get_patient_specific_data(self, time_index):
        """Generate consistent vital signs for the same patient across all nurses"""
        # Use patient ID as seed for consistent random data
        random.seed(self.random_seed + time_index)
        
        # Base values for this patient
        base_hr = 72 + (self.patient_id % 20) - 10  # 62-82 range based on patient ID
        base_temp = 98.6 + (self.patient_id % 10) * 0.1 - 0.5  # 98.1-99.1 range
        base_systolic = 120 + (self.patient_id % 15) - 7  # 113-127 range
        
        # Add some realistic variation but keep it consistent across nurses
        hr_variation = math.sin(time_index * 0.5) * 8 + random.uniform(-3, 3)
        temp_variation = math.sin(time_index * 0.2) * 0.8 + random.uniform(-0.3, 0.3)
        bp_variation = math.sin(time_index * 0.3) * 6 + random.uniform(-2, 2)
        
        hr = int(base_hr + hr_variation)
        temp = round(base_temp + temp_variation, 1)
        systolic = int(base_systolic + bp_variation)
        diastolic = max(60, systolic - random.randint(35, 45))
        
        # Ensure values are within realistic ranges
        hr = max(60, min(130, hr))
        temp = max(97.0, min(102.0, temp))
        systolic = max(100, min(150, systolic))
        diastolic = max(60, min(100, diastolic))
        
        return hr, temp, systolic, diastolic
        
    def update_values(self, time_index, alerts=None):
        """Update the graph with new sensor values"""
        if alerts is None:
            alerts = []
            
        # Get consistent data for this patient
        hr, temp, systolic, diastolic = self.get_patient_specific_data(time_index)
        
        # Add new data points
        self.time_points.append(time_index)
        self.heart_rate_data.append(hr)
        self.temperature_data.append(temp)
        self.systolic_data.append(systolic)
        self.diastolic_data.append(diastolic)
        
        # Update monitoring status display
        self.update_monitoring_status()
        
        # Clear canvas and redraw
        self.canvas.delete("graph")
        self.draw_graph_lines()
        self.update_value_display(hr, temp, systolic, diastolic, alerts)
        
    def update_monitoring_status(self):
        """Update the monitoring status display"""
        # Get current monitoring status
        monitoring_status = self.sync_manager.get_patient_monitoring_status(self.patient_id)
        other_nurses = [n for n in monitoring_status['monitoring_nurses'] if n != self.nurse_id]
        
        # Update the status text
        self.canvas.delete("monitoring_status")
        
        if other_nurses:
            monitoring_text = f"👥 Multiple Monitoring: {self.nurse_id} + {len(other_nurses)} other(s)"
            color = 'blue'
            # Show other nurse IDs if there are not too many
            if len(other_nurses) <= 2:
                monitoring_text = f"👥 Multiple Monitoring: {self.nurse_id}, {', '.join(other_nurses)}"
        else:
            monitoring_text = f"👤 Single Monitoring: {self.nurse_id}"
            color = 'green'
        
        self.canvas.create_text(self.width//2, 40, text=monitoring_text, 
                               font=('Arial', 9, 'bold'), fill=color, tags="monitoring_status")
        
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

# Test function to demonstrate the feature
def test_consistent_data():
    """Test that same patient shows same data on different graphs"""
    print("Testing consistent patient data...")
    
    # Simulate two nurses monitoring same patient
    patient_id = 123
    time_index = 10
    
    # Both should get same data
    graph1 = SensorGraph(None, "John Doe", "Nurse_Alice", None, patient_id)
    graph2 = SensorGraph(None, "John Doe", "Nurse_Bob", None, patient_id)
    
    hr1, temp1, sys1, dia1 = graph1.get_patient_specific_data(time_index)
    hr2, temp2, sys2, dia2 = graph2.get_patient_specific_data(time_index)
    
    print(f"Nurse Alice: HR={hr1}, Temp={temp1}, BP={sys1}/{dia1}")
    print(f"Nurse Bob:   HR={hr2}, Temp={temp2}, BP={sys2}/{dia2}")
    print(f"Data matches: {hr1 == hr2 and temp1 == temp2 and sys1 == sys2 and dia1 == dia2}")

if __name__ == "__main__":
    test_consistent_data()