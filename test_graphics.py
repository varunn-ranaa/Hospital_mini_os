import tkinter as tk
from tkinter import ttk
from visualization.sensor_graph import SimpleSensorGraph
from visualization.process_visualizer import ProcessVisualizer
from ipc.sync_manager import SyncManager

def test_sensor_graph():
    root = tk.Tk()
    root.title("Test Sensor Graph")
    graph = SimpleSensorGraph(root, "Test Patient")
    root.mainloop()

def test_process_visualizer():
    root = tk.Tk()
    root.title("Test Process Visualizer")
    sync_manager = SyncManager()
    visualizer = ProcessVisualizer(root, sync_manager)
    root.mainloop()

if __name__ == "__main__":
    # Test sensor graph
    test_sensor_graph()
    
    # Test process visualizer  
    # test_process_visualizer()