# 🏥 Hospital Mini OS

**A GUI-based Operating System Concepts Simulation for Hospital Environment**

An educational project that demonstrates core operating system principles (multi-threading, inter-process communication, process monitoring, resource management) through a hospital management system simulation.

---

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Project Structure](#project-structure)
- [System Requirements](#system-requirements)
- [Installation](#installation)
- [Usage](#usage)
- [Core Components](#core-components)
- [OS Concepts Demonstrated](#os-concepts-demonstrated)
- [File Descriptions](#file-descriptions)
- [Contributing](#contributing)
- [License](#license)

---

## 🎯 Overview

Hospital Mini OS is an interactive simulation that demonstrates fundamental operating system concepts through a realistic hospital management scenario. It provides a hands-on learning experience for understanding:

- **Process Management** - Multiple roles working concurrently (Doctors, Nurses, Pharmacists, Receptionists)
- **Inter-Process Communication (IPC)** - Shared memory and synchronization between processes
- **Resource Management** - Patient queues, medicine stock management
- **System Monitoring** - Real-time process and system resource visualization
- **Concurrent Operations** - Multi-threaded task execution

---

## ✨ Features

### 👥 Multi-Role System
- **Receptionist** - Patient registration and queue management
- **Doctor** - Patient diagnosis and treatment assignment
- **Nurse** - Patient care and medication administration
- **Pharmacist** - Medicine stock management and prescription fulfillment

### 📊 Real-Time Monitoring
- **Process Monitor** - Real-time CPU, memory, and system resource visualization
- **Activity Dashboard** - System events and operation logs
- **Performance Graphs** - Dynamic visualization of system metrics

### 🔄 IPC & Synchronization
- **Shared Memory System** - Data sharing between different roles
- **Synchronization Manager** - Thread-safe operations using locks
- **System Event Logging** - Comprehensive audit trail

### 💾 Data Persistence
- **JSON-based Storage** - Patient records, medicine inventory, system logs
- **State Management** - Persistent data across sessions

---

## 📁 Project Structure

```
Hospital_Mini_OS/
├── main.py                      # Application entry point
├── hospital_os.py               # Main OS simulation logic
├── requirements.txt             # Python dependencies
├── run_hospital_os.bat           # Windows batch runner
│
├── roles/                        # Role implementations
│   ├── __init__.py
│   ├── receptionist.py           # Patient reception & registration
│   ├── doctor.py                 # Diagnosis & treatment
│   ├── nurse.py                  # Patient care operations
│   └── pharmacist.py             # Medicine management
│
├── ipc/                          # Inter-Process Communication
│   ├── __init__.py
│   ├── shared_memory.py          # Shared data storage & access
│   ├── sync_manager.py           # Thread synchronization
│
├── visualization/               # System monitoring & visualization
│   ├── __init__.py
│   ├── process_monitor.py        # Real-time system monitor
│   ├── process_visualizer.py     # Visualization utilities
│   └── sensor_graph.py           # Data graphing
│
├── data/                         # Data storage
│   ├── patients.json             # Patient records
│   ├── medicine_stock.json       # Medicine inventory
│   └── system_log.json           # System events log
│


## 🖥️ System Requirements

- **Python:** 3.7 or higher
- **OS:** Windows, macOS, or Linux
- **Display:** Minimum 1024x768 resolution recommended
- **Memory:** 512 MB RAM minimum

---

## 📦 Installation

### Step 1: Clone or Download Project
```bash
cd Hospital_Mini_OS
```

### Step 2: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 3: Verify Installation
```bash
python -c "import tkinter; print('Tkinter OK')"
```

---

## 🚀 Usage

### Option 1: Run on Windows (Recommended)
Double-click the batch file:
```bash
run_hospital_os.bat
```

### Option 2: Command Line
```bash
python main.py
```

### Option 3: Direct Python
```bash
python3 main.py
```

---

## 🎓 Core Components

### 1. **HospitalMiniOS** (`hospital_os.py`)
Main operating system simulation engine
- Initializes all subsystems
- Manages role windows
- Coordinates IPC and synchronization
- Provides central GUI interface

### 2. **SharedMemory** (`ipc/shared_memory.py`)
Simulates shared memory for inter-process communication
- Patient data access and updates
- Medicine inventory management
- System event logging
- Thread-safe data operations

### 3. **SyncManager** (`ipc/sync_manager.py`)
Handles process synchronization and mutual exclusion
- Thread locks for critical sections
- Resource allocation tracking
- Deadlock prevention

### 4. **ProcessMonitor** (`visualization/process_monitor.py`)
Real-time system resource visualization
- CPU and memory usage graphs
- Process status monitoring
- Real-time metrics updates
- System performance analytics

### 5. **Role Classes**
Individual role implementations:
- `ReceptionistRole` - Patient intake and registration
- `DoctorRole` - Diagnosis and prescription
- `NurseRole` - Patient care execution
- `PharmacistRole` - Prescription fulfillment

---

## 🔧 OS Concepts Demonstrated

| OS Concept | Implementation |
|-----------|-----------------|
| **Process Management** | Multiple concurrent role threads |
| **Thread Synchronization** | Locks and mutex in SyncManager |
| **Shared Memory** | JSON-based SharedMemory class |
| **Inter-Process Communication** | Event logging and data sharing |
| **Resource Management** | Patient queues and medicine inventory |
| **Scheduling** | Task prioritization in role operations |
| **Monitoring & Metrics** | Real-time system resource visualization |
| **Data Persistence** | File-based state management |

---

## 📄 File Descriptions

| File | Purpose |
|------|---------|
| `main.py` | Entry point with splash screen and initialization |
| `hospital_os.py` | Core OS simulation and main GUI window |
| `roles/doctor.py` | Doctor role with diagnosis UI |
| `roles/nurse.py` | Nurse role with patient care UI |
| `roles/pharmacist.py` | Pharmacist role with medicine management |
| `roles/receptionist.py` | Receptionist role with registration UI |
| `ipc/shared_memory.py` | Shared data storage and access layer |
| `ipc/sync_manager.py` | Thread synchronization utilities |
| `visualization/process_monitor.py` | System monitoring dashboard |
| `visualization/process_visualizer.py` | Graph and chart visualization |
| `visualization/sensor_graph.py` | Real-time data graphing |
| `data/patients.json` | Patient records database |
| `data/medicine_stock.json` | Medicine inventory |
| `data/system_log.json` | System event log |

---

## 🛠️ Development

### Directory Setup for Development
```bash
# Create virtual environment
python -m venv venv
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run project
python main.py
```

### Testing
```bash
# Test imports
python test_imports.py

# Test graphics
python test_graphics.py
```

---

## 🔍 How to Use Each Role

### Receptionist
1. Click "Receptionist" from main menu
2. Register new patients or view existing ones
3. Manage patient queue

### Doctor
1. Click "Doctor" from main menu
2. Select a patient from the queue
3. Perform diagnosis and assign treatment
4. Write prescriptions

### Nurse
1. Click "Nurse" from main menu
2. View assigned patients
3. Administer medication and update patient status

### Pharmacist
1. Click "Pharmacist" from main menu
2. View pending prescriptions
3. Dispense medicines and manage stock inventory

### System Monitor
1. Click "Process Monitor" from main menu
2. View real-time system metrics
3. Monitor resource usage and performance

---

## 💡 Learning Outcomes

Upon working with this project, you will understand:

✅ How operating systems manage multiple processes  
✅ Thread synchronization and mutual exclusion  
✅ Inter-process communication mechanisms  
✅ Resource allocation and scheduling  
✅ System monitoring and performance analysis  
✅ Concurrent programming challenges and solutions  

---

## 📝 Notes

- Data is persisted in JSON files in the `data/` directory
- The system maintains a complete audit log in `system_log.json`
- All operations are thread-safe through SyncManager
- The application requires a graphical display (X11, Windows, or macOS GUI)

---

## 🐛 Troubleshooting

**Issue: Tkinter not found**
```bash
# Windows
python -m pip install tk

# Ubuntu/Debian
sudo apt-get install python3-tk

# macOS
brew install python-tk
```

**Issue: Module import errors**
- Ensure you're running from the project root directory
- Check that all files in `roles/`, `ipc/`, and `visualization/` directories are present
- Reinstall dependencies: `pip install -r requirements.txt`

**Issue: Graphics/Monitor not displaying**
- Ensure your system has a graphical display
- On Linux, ensure X11 is properly configured
- Check matplotlib and numpy installations

---

## 📚 References

- Python Tkinter Documentation: https://docs.python.org/3/library/tkinter.html
- Threading & Synchronization: https://docs.python.org/3/library/threading.html
- Matplotlib: https://matplotlib.org/
- psutil: https://psutil.readthedocs.io/

---

## 👨‍💻 Author

**PBL Project - GEHU**

An operating systems learning initiative through Project Based Learning

---

## 📄 License

This project is provided for educational purposes.

---

## ✨ Acknowledgments

Built as part of a Project-Based Learning (PBL) initiative at GEHU to demonstrate core operating system concepts in an interactive and engaging manner.

---

**Happy Learning! 🚀**
