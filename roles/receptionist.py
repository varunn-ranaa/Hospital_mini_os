import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
from datetime import datetime

class ReceptionistRole:
    def __init__(self, parent, shared_memory, sync_manager):
        self.parent = parent
        self.shared_memory = shared_memory
        self.sync_manager = sync_manager
        
        self.frame = ttk.Frame(parent)
        self.setup_ui()
        
    def setup_ui(self):
        """Setup receptionist user interface"""
        # Title
        title_label = ttk.Label(self.frame, text="🏥 Receptionist - Patient Registration", 
                               font=('Arial', 14, 'bold'))
        title_label.pack(pady=10)
        
        # Patient registration form
        form_frame = ttk.LabelFrame(self.frame, text="Register New Patient")
        form_frame.pack(fill='x', padx=10, pady=5)
        
        # Name
        ttk.Label(form_frame, text="Full Name:").grid(row=0, column=0, padx=5, pady=5, sticky='w')
        self.name_entry = ttk.Entry(form_frame, width=30)
        self.name_entry.grid(row=0, column=1, padx=5, pady=5)
        
        # Age
        ttk.Label(form_frame, text="Age:").grid(row=1, column=0, padx=5, pady=5, sticky='w')
        self.age_entry = ttk.Entry(form_frame, width=10)
        self.age_entry.grid(row=1, column=1, padx=5, pady=5, sticky='w')
        
        # Gender
        ttk.Label(form_frame, text="Gender:").grid(row=2, column=0, padx=5, pady=5, sticky='w')
        self.gender_var = tk.StringVar(value="Male")
        ttk.Radiobutton(form_frame, text="Male", variable=self.gender_var, value="Male").grid(row=2, column=1, sticky='w')
        ttk.Radiobutton(form_frame, text="Female", variable=self.gender_var, value="Female").grid(row=2, column=2, sticky='w')
        
        # Symptoms
        ttk.Label(form_frame, text="Symptoms:").grid(row=3, column=0, padx=5, pady=5, sticky='w')
        self.symptoms_text = tk.Text(form_frame, width=40, height=4)
        self.symptoms_text.grid(row=3, column=1, columnspan=2, padx=5, pady=5)
        
        # Buttons
        button_frame = ttk.Frame(form_frame)
        button_frame.grid(row=4, column=0, columnspan=3, pady=10)
        
        ttk.Button(button_frame, text="Register Patient", 
                  command=self.register_patient).pack(side='left', padx=5)
        ttk.Button(button_frame, text="Clear Form", 
                  command=self.clear_form).pack(side='left', padx=5)
        
        # Patient list
        list_frame = ttk.LabelFrame(self.frame, text="Registered Patients")
        list_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        self.patient_tree = ttk.Treeview(list_frame, columns=('ID', 'Name', 'Age', 'Gender', 'Status'), show='headings')
        self.patient_tree.heading('ID', text='ID')
        self.patient_tree.heading('Name', text='Name')
        self.patient_tree.heading('Age', text='Age')
        self.patient_tree.heading('Gender', text='Gender')
        self.patient_tree.heading('Status', text='Status')
        
        self.patient_tree.column('ID', width=50)
        self.patient_tree.column('Name', width=150)
        self.patient_tree.column('Age', width=50)
        self.patient_tree.column('Gender', width=80)
        self.patient_tree.column('Status', width=100)
        
        self.patient_tree.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Load existing patients
        self.load_patients()
        
    def register_patient(self):
        """Register a new patient"""
        name = self.name_entry.get().strip()
        age = self.age_entry.get().strip()
        symptoms = self.symptoms_text.get("1.0", tk.END).strip()
        
        if not name or not age or not symptoms:
            messagebox.showerror("Error", "Please fill all fields")
            return
            
        try:
            age = int(age)
        except ValueError:
            messagebox.showerror("Error", "Age must be a number")
            return
            
        # Acquire mutex for shared memory access
        with self.sync_manager.patient_mutex:
            # Read current patient data
            data = self.shared_memory.get_patient_data()
                
            # Create new patient
            patient_id = data["next_id"]
            new_patient = {
                "id": patient_id,
                "name": name,
                "age": age,
                "gender": self.gender_var.get(),
                "symptoms": symptoms,
                "status": "Waiting",
                "vitals": {
                    "heart_rate": 72,
                    "temperature": 98.6,
                    "blood_pressure": "120/80"
                },
                "prescription": "",
                "registered_at": datetime.now().isoformat()
            }
            
            data["patients"].append(new_patient)
            data["next_id"] = patient_id + 1
            
            # Write back to shared memory
            try:
                with open(self.shared_memory.patient_file, 'w') as f:
                    json.dump(data, f, indent=2)
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save patient data: {e}")
                return
                
            # Add to process scheduling queue
            self.sync_manager.add_to_schedule(f"Patient_{patient_id}", "Patient Process")
            
        messagebox.showinfo("Success", f"Patient {name} registered successfully!\nPatient ID: {patient_id}")
        self.clear_form()
        self.load_patients()
        
    def clear_form(self):
        """Clear the registration form"""
        self.name_entry.delete(0, tk.END)
        self.age_entry.delete(0, tk.END)
        self.symptoms_text.delete("1.0", tk.END)
        self.gender_var.set("Male")
        
    def load_patients(self):
        """Load and display ALL registered patients"""
        # Clear existing items
        for item in self.patient_tree.get_children():
            self.patient_tree.delete(item)
            
        try:
            data = self.shared_memory.get_patient_data()
            print(f"✅ Loaded {len(data['patients'])} patients in Receptionist")
                
            for patient in data["patients"]:
                self.patient_tree.insert('', 'end', values=(
                    patient["id"],
                    patient["name"],
                    patient["age"],
                    patient["gender"],
                    patient["status"]
                ))
        except Exception as e:
            print(f"❌ Error loading patients in Receptionist: {e}")
            
    def get_frame(self):
        return self.frame