import json
import os
import threading
from datetime import datetime
import random

class SharedMemory:
    def __init__(self):
        self.data_dir = "data"
        self.patient_file = os.path.join(self.data_dir, "patients.json")
        self.medicine_file = os.path.join(self.data_dir, "medicine_stock.json")
        self.system_log_file = os.path.join(self.data_dir, "system_log.json")
        self._ensure_data_dir()
        self._initialize_files()
        
    def _ensure_data_dir(self):
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)
            
    def _initialize_files(self):
        # Initialize patient data
        if not os.path.exists(self.patient_file):
            initial_patients = {
                "patients": [
                    {
                        "id": 1,
                        "name": "John Doe",
                        "age": 45,
                        "gender": "Male",
                        "symptoms": "Fever and headache",
                        "status": "Diagnosed",
                        "vitals": {
                            "heart_rate": 85,
                            "temperature": 99.1,
                            "blood_pressure": "125/82"
                        },
                        "diagnosis": "Viral fever",
                        "prescription": "Paracetamol 500mg, 3 times daily for 3 days",
                        "registered_at": "2024-01-01T10:00:00",
                        "diagnosed_at": "2024-01-01T10:30:00"
                    }
                ],
                "next_id": 2
            }
            with open(self.patient_file, 'w') as f:
                json.dump(initial_patients, f, indent=2)
                
        # Initialize medicine stock
        if not os.path.exists(self.medicine_file):
            initial_stock = {
                "Paracetamol": 100,
                "Ibuprofen": 80,
                "Amoxicillin": 50,
                "Aspirin": 120,
                "Vitamins": 200
            }
            with open(self.medicine_file, 'w') as f:
                json.dump(initial_stock, f, indent=2)
                
        # Initialize system log
        if not os.path.exists(self.system_log_file):
            initial_log = {
                "logs": [
                    {
                        "timestamp": datetime.now().isoformat(),
                        "type": "SYSTEM_START",
                        "process": "OS",
                        "description": "Hospital Mini OS initialized"
                    }
                ]
            }
            with open(self.system_log_file, 'w') as f:
                json.dump(initial_log, f, indent=2)
    
    def log_system_event(self, event_type, process_name, description):
        """Log system events for monitoring"""
        try:
            with open(self.system_log_file, 'r+') as f:
                data = json.load(f)
                log_entry = {
                    "timestamp": datetime.now().isoformat(),
                    "type": event_type,
                    "process": process_name,
                    "description": description
                }
                data["logs"].append(log_entry)
                # Keep only last 100 logs
                if len(data["logs"]) > 100:
                    data["logs"] = data["logs"][-100:]
                f.seek(0)
                json.dump(data, f, indent=2)
                f.truncate()
        except Exception as e:
            print(f"Error logging event: {e}")

    def get_patient_data(self):
        """Get all patient data"""
        try:
            with open(self.patient_file, 'r') as f:
                return json.load(f)
        except Exception as e:
            print(f"Error reading patient data: {e}")
            return {"patients": [], "next_id": 1}

    def get_medicine_stock(self):
        """Get medicine stock data"""
        try:
            with open(self.medicine_file, 'r') as f:
                return json.load(f)
        except Exception as e:
            print(f"Error reading medicine stock: {e}")
            return {}
        
# shared_memory.py mein yeh method add karo
def notify_patient_update(self):
    """Notify all components that patient data has been updated"""
    # Yeh method sabko batayegi ki data update hua hai
    print("🔔 Patient data updated - notifying all components")

def get_current_time(self):
    """Get current timestamp"""
    return datetime.now().isoformat()