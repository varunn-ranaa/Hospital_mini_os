import tkinter as tk
from tkinter import ttk, messagebox
import json
from datetime import datetime

class DoctorRole:
    def __init__(self, parent, shared_memory, sync_manager):
        self.parent = parent
        self.shared_memory = shared_memory
        self.sync_manager = sync_manager
        self.current_patient = None
        
        self.frame = ttk.Frame(parent)
        self.setup_ui()
        
    def setup_ui(self):
        """Setup doctor user interface"""
        # Title
        title_label = ttk.Label(self.frame, text="👨‍⚕️ Doctor - Patient Diagnosis", 
                               font=('Arial', 14, 'bold'))
        title_label.pack(pady=10)
        
        # Patient selection
        selection_frame = ttk.LabelFrame(self.frame, text="Select Patient")
        selection_frame.pack(fill='x', padx=10, pady=5)
        
        ttk.Label(selection_frame, text="Choose Patient:").pack(side='left', padx=5)
        self.patient_var = tk.StringVar()
        self.patient_combo = ttk.Combobox(selection_frame, textvariable=self.patient_var, state="readonly", width=40)
        self.patient_combo.pack(side='left', padx=5, fill='x', expand=True)
        self.patient_combo.bind('<<ComboboxSelected>>', self.on_patient_select)
        
        ttk.Button(selection_frame, text="Refresh List", 
                  command=self.load_patients).pack(side='left', padx=5)
        
        # Patient info frame
        self.info_frame = ttk.LabelFrame(self.frame, text="Patient Information")
        self.info_frame.pack(fill='x', padx=10, pady=5)
        
        # Diagnosis frame
        diag_frame = ttk.LabelFrame(self.frame, text="Diagnosis & Treatment")
        diag_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        ttk.Label(diag_frame, text="Diagnosis:").pack(anchor='w', padx=5, pady=2)
        self.diagnosis_text = tk.Text(diag_frame, width=60, height=4)
        self.diagnosis_text.pack(fill='x', padx=5, pady=5)
        
        ttk.Label(diag_frame, text="Prescription:").pack(anchor='w', padx=5, pady=2)
        self.prescription_text = tk.Text(diag_frame, width=60, height=4)
        self.prescription_text.pack(fill='x', padx=5, pady=5)
        
        # Buttons
        button_frame = ttk.Frame(diag_frame)
        button_frame.pack(pady=10)
        
        ttk.Button(button_frame, text="Submit Diagnosis", 
                  command=self.submit_diagnosis).pack(side='left', padx=5)
        ttk.Button(button_frame, text="Clear Form", 
                  command=self.clear_form).pack(side='left', padx=5)
        
        # Load initial patient list
        self.load_patients()
        
    def load_patients(self):
        """Load ALL patients - NO FILTERING"""
        try:
            with self.sync_manager.patient_mutex:
                data = self.shared_memory.get_patient_data()
                
                # Show ALL patients regardless of status - NO FILTERING
                all_patients = data["patients"]
                patient_names = [f"{p['name']} (ID: {p['id']}) - {p.get('status', 'Admitted')}" for p in all_patients]
                
                self.patient_combo['values'] = patient_names
                print(f"✅ Doctor: Loaded {len(patient_names)} patients (ALL STATUSES)")
                
                # Debug: Print all patients
                print("📋 All patients in Doctor dropdown:")
                for p in all_patients:
                    print(f"   - {p['name']} : {p.get('status', 'Admitted')}")
                
        except Exception as e:
            print(f"❌ Error loading patients in Doctor: {e}")
            self.patient_combo['values'] = ["Error loading patients"]
            
    def on_patient_select(self, event):
        """Handle patient selection"""
        selected = self.patient_var.get()
        if not selected:
            return
            
        try:
            # Extract patient ID from the string
            if " (ID:" in selected:
                patient_id_str = selected.split("(ID: ")[1].split(")")[0]
                patient_id = int(patient_id_str)
            else:
                messagebox.showerror("Error", "Invalid patient selection format")
                return
            
            # Load patient data
            with self.sync_manager.patient_mutex:
                data = self.shared_memory.get_patient_data()
                patient = next((p for p in data["patients"] if p["id"] == patient_id), None)
                
                if patient:
                    self.current_patient = patient
                    self.display_patient_info(patient)
                    print(f"✅ Selected patient: {patient['name']} (Status: {patient.get('status', 'Admitted')})")
                else:
                    messagebox.showerror("Error", "Patient not found")
                    
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load patient data: {e}")
            
    def display_patient_info(self, patient):
        """Display patient information"""
        # Clear previous info
        for widget in self.info_frame.winfo_children():
            widget.destroy()
            
        # Create info display
        info_text = f"""Name: {patient['name']}
Age: {patient['age']} | Gender: {patient['gender']}
Status: {patient.get('status', 'Admitted')}
Symptoms: {patient['symptoms']}"""
        
        # Add diagnosis if exists
        if patient.get('diagnosis'):
            info_text += f"\nPrevious Diagnosis: {patient['diagnosis']}"
        if patient.get('prescription'):
            info_text += f"\nPrevious Prescription: {patient['prescription']}"
        
        info_label = ttk.Label(self.info_frame, text=info_text, justify='left')
        info_label.pack(padx=5, pady=5, anchor='w')
        
    def submit_diagnosis(self):
        """Submit diagnosis and prescription"""
        if not self.current_patient:
            messagebox.showerror("Error", "Please select a patient first")
            return
            
        diagnosis = self.diagnosis_text.get("1.0", tk.END).strip()
        prescription = self.prescription_text.get("1.0", tk.END).strip()
        
        if not diagnosis or not prescription:
            messagebox.showerror("Error", "Please provide both diagnosis and prescription")
            return
            
        try:
            with self.sync_manager.patient_mutex:
                # Read current data
                data = self.shared_memory.get_patient_data()
                    
                # Update patient
                patient_updated = False
                for patient in data["patients"]:
                    if patient["id"] == self.current_patient["id"]:
                        patient["diagnosis"] = diagnosis
                        patient["prescription"] = prescription
                        patient["status"] = "Diagnosed"
                        patient["diagnosed_at"] = datetime.now().isoformat()
                        patient_updated = True
                        
                        print(f"🩺 DOCTOR: Diagnosed {patient['name']} - Status changed to: {patient['status']}")
                        break
                        
                if not patient_updated:
                    messagebox.showerror("Error", "Patient not found in database")
                    return
                    
                # Write back
                with open(self.shared_memory.patient_file, 'w') as f:
                    json.dump(data, f, indent=2)
                    
                print(f"💾 Diagnosis saved for {self.current_patient['name']}")
                
            messagebox.showinfo("Success", f"Diagnosis submitted for {self.current_patient['name']}!\nPatient is now ready for nurse monitoring.")
            self.clear_form()
            self.load_patients()  # Refresh the list to show updated status
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to submit diagnosis: {e}")
            
    def clear_form(self):
        """Clear diagnosis form"""
        self.diagnosis_text.delete("1.0", tk.END)
        self.prescription_text.delete("1.0", tk.END)
        self.current_patient = None
        self.patient_var.set("")
        
        # Clear info frame
        for widget in self.info_frame.winfo_children():
            widget.destroy()
            
    def get_frame(self):
        return self.frame
    
def submit_diagnosis(self):
    """Submit diagnosis and prescription - DEBUGGED VERSION"""
    if not self.current_patient:
        messagebox.showerror("Error", "Please select a patient first")
        return
        
    diagnosis = self.diagnosis_text.get("1.0", tk.END).strip()
    prescription = self.prescription_text.get("1.0", tk.END).strip()
    
    if not diagnosis or not prescription:
        messagebox.showerror("Error", "Please provide both diagnosis and prescription")
        return
        
    try:
        with self.sync_manager.patient_mutex:
            # Read current data
            data = self.shared_memory.get_patient_data()
            print(f"🩺 DOCTOR DEBUG: Read patient data, total patients: {len(data['patients'])}")
                
            # Update patient
            patient_updated = False
            for patient in data["patients"]:
                if patient["id"] == self.current_patient["id"]:
                    print(f"🩺 DOCTOR DEBUG: Updating patient {patient['name']} (ID: {patient['id']})")
                    print(f"🩺 DOCTOR DEBUG: Old status: {patient.get('status', 'None')}")
                    print(f"🩺 DOCTOR DEBUG: Old prescription: {patient.get('prescription', 'None')}")
                    
                    patient["diagnosis"] = diagnosis
                    patient["prescription"] = prescription
                    patient["status"] = "Diagnosed"  # ✅ Ensure exact status
                    patient["diagnosed_at"] = datetime.now().isoformat()
                    patient_updated = True
                    
                    print(f"🩺 DOCTOR DEBUG: New status: {patient['status']}")
                    print(f"🩺 DOCTOR DEBUG: New prescription: {patient['prescription'][:50]}...")
                    break
                    
            if not patient_updated:
                messagebox.showerror("Error", "Patient not found in database")
                return
                
            # Write back
            with open(self.shared_memory.patient_file, 'w') as f:
                json.dump(data, f, indent=2)
                
            print(f"💾 DOCTOR DEBUG: Diagnosis saved for {self.current_patient['name']}")
            
        # Verify the write worked
        with self.sync_manager.patient_mutex:
            verify_data = self.shared_memory.get_patient_data()
            verified_patient = next((p for p in verify_data["patients"] if p["id"] == self.current_patient["id"]), None)
            if verified_patient:
                print(f"✅ DOCTOR DEBUG: VERIFIED - Status: {verified_patient['status']}, Prescription: {verified_patient['prescription'][:30]}...")
            else:
                print("❌ DOCTOR DEBUG: VERIFICATION FAILED - Patient not found after save!")
                
        messagebox.showinfo("Success", f"Diagnosis submitted for {self.current_patient['name']}!\nPatient is now ready for pharmacist.")
        self.clear_form()
        self.load_patients()  # Refresh the list to show updated status
        
    except Exception as e:
        print(f"❌ DOCTOR DEBUG: Error: {e}")
        messagebox.showerror("Error", f"Failed to submit diagnosis: {e}")