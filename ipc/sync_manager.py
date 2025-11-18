import threading
import time
from collections import deque
import random

class SyncManager:
    def __init__(self):
        # Mutex for shared resource access
        self.patient_mutex = threading.Lock()
        self.medicine_mutex = threading.Lock()
        
        # Semaphore for nurse monitoring (max 2 nurses at once)
        self.nurse_semaphore = threading.BoundedSemaphore(2)
        
        # Deadlock simulation locks
        self.deadlock_lock1 = threading.Lock()
        self.deadlock_lock2 = threading.Lock()
        self.deadlock_active = False
        
        # Process scheduling queue
        self.process_queue = deque()
        self.queue_lock = threading.Lock()
        
        # Active processes tracking with detailed info
        self.active_processes = {}
        self.process_counter = 0
        
        # Nurse monitoring sessions tracking
        self.nurse_sessions = {}  # nurse_id -> patient_info
        
        # Patient monitoring locks (Reader-Writer pattern)
        self.patient_monitoring_locks = {}  # patient_id -> {'lock': threading.Lock, 'readers': int}
        self.patient_lock = threading.Lock()  # For accessing patient_monitoring_locks
        
        print("🔄 Sync Manager initialized with 2 nurse slots and patient monitoring locks")

    def acquire_nurse_slot(self, nurse_id, patient_name=None):
        """Acquire nurse semaphore slot with proper tracking"""
        print(f"🔍 {nurse_id} requesting semaphore slot...")
        
        acquired = self.nurse_semaphore.acquire(blocking=False)
        
        if acquired:
            # Successfully acquired slot
            self.nurse_sessions[nurse_id] = {
                "patient": patient_name,
                "start_time": time.time(),
                "status": "active"
            }
            self.active_processes[nurse_id] = {
                "type": "Nurse",
                "status": "Monitoring", 
                "start_time": time.time(),
                "patient": patient_name
            }
            print(f"✅ {nurse_id} acquired semaphore slot")
            print(f"   Available slots: {self.nurse_semaphore._value}/2")
            print(f"   Active sessions: {list(self.nurse_sessions.keys())}")
        else:
            print(f"❌ {nurse_id} failed - no slots available")
            print(f"   Available slots: {self.nurse_semaphore._value}/2")
            
        return acquired
    
    def release_nurse_slot(self, nurse_id):
        """Release nurse semaphore slot and cleanup"""
        print(f"🔍 Releasing semaphore slot for {nurse_id}")
        
        if nurse_id in self.nurse_sessions:
            del self.nurse_sessions[nurse_id]
            print(f"✅ Removed {nurse_id} from sessions")
            
        if nurse_id in self.active_processes:
            del self.active_processes[nurse_id]
            print(f"✅ Removed {nurse_id} from active processes")
            
        try:
            self.nurse_semaphore.release()
            print(f"✅ Semaphore released for {nurse_id}")
            print(f"   Available slots after release: {self.nurse_semaphore._value}/2")
        except ValueError as e:
            print(f"⚠️  Semaphore already released for {nurse_id}")

    def acquire_patient_read_lock(self, patient_id, nurse_id):
        """Acquire read lock for patient monitoring (multiple readers allowed)"""
        with self.patient_lock:
            if patient_id not in self.patient_monitoring_locks:
                self.patient_monitoring_locks[patient_id] = {
                    'lock': threading.Lock(),
                    'readers': 0,
                    'monitoring_nurses': []
                }
            
            patient_lock_info = self.patient_monitoring_locks[patient_id]
        
        # Acquire the patient-specific lock
        patient_lock_info['lock'].acquire()
        try:
            patient_lock_info['readers'] += 1
            patient_lock_info['monitoring_nurses'].append(nurse_id)
            print(f"📖 {nurse_id} acquired READ lock for Patient {patient_id}")
            print(f"   Current readers: {patient_lock_info['readers']}")
            print(f"   Monitoring nurses: {patient_lock_info['monitoring_nurses']}")
            return True
        finally:
            patient_lock_info['lock'].release()

    def release_patient_read_lock(self, patient_id, nurse_id):
        """Release read lock for patient monitoring"""
        with self.patient_lock:
            if patient_id not in self.patient_monitoring_locks:
                return False
            
            patient_lock_info = self.patient_monitoring_locks[patient_id]
        
        # Acquire the patient-specific lock
        patient_lock_info['lock'].acquire()
        try:
            if nurse_id in patient_lock_info['monitoring_nurses']:
                patient_lock_info['monitoring_nurses'].remove(nurse_id)
                patient_lock_info['readers'] = max(0, patient_lock_info['readers'] - 1)
                print(f"📖 {nurse_id} released READ lock for Patient {patient_id}")
                print(f"   Remaining readers: {patient_lock_info['readers']}")
                print(f"   Monitoring nurses: {patient_lock_info['monitoring_nurses']}")
                
                # Clean up if no readers
                if patient_lock_info['readers'] == 0:
                    with self.patient_lock:
                        del self.patient_monitoring_locks[patient_id]
                        print(f"🧹 Cleaned up locks for Patient {patient_id}")
                return True
            return False
        finally:
            patient_lock_info['lock'].release()

    def get_patient_monitoring_status(self, patient_id):
        """Get current monitoring status for a patient"""
        with self.patient_lock:
            if patient_id in self.patient_monitoring_locks:
                info = self.patient_monitoring_locks[patient_id]
                return {
                    'readers': info['readers'],
                    'monitoring_nurses': info['monitoring_nurses'].copy()
                }
            return {'readers': 0, 'monitoring_nurses': []}
    
    def get_nurse_status(self):
        """Get current nurse semaphore status"""
        return {
            'available_slots': self.nurse_semaphore._value,
            'total_slots': 2,
            'active_nurses': list(self.nurse_sessions.keys()),
            'nurse_sessions': self.nurse_sessions.copy()
        }
    
    def add_to_schedule(self, process_name, process_type):
        """Add process to scheduling queue"""
        with self.queue_lock:
            process_id = self.process_counter
            self.process_counter += 1
            process_info = {
                'id': process_id,
                'name': process_name,
                'type': process_type,
                'arrival_time': time.time(),
                'status': 'waiting'
            }
            self.process_queue.append(process_info)
            self.active_processes[process_name] = {
                'type': process_type,
                'status': 'waiting',
                'start_time': time.time()
            }
            
            print(f"📥 Added {process_name} to scheduling queue")
            return process_id
    
    def get_next_process(self):
        """FIFO scheduling - get next process"""
        with self.queue_lock:
            if self.process_queue:
                process = self.process_queue.popleft()
                self.active_processes[process['name']]['status'] = 'running'
                print(f"🎯 Scheduled process: {process['name']}")
                return process
            return None
    
    def complete_process(self, process_name):
        """Mark process as completed"""
        if process_name in self.active_processes:
            del self.active_processes[process_name]
            print(f"✅ Completed process: {process_name}")

    def simulate_patient_deadlock(self, patient_id):
        """Simulate real deadlock between Doctor and Pharmacist for a patient"""
        if self.deadlock_active:
            return "Deadlock already active!"
            
        self.deadlock_active = True
        print(f"🚨 Starting deadlock simulation for Patient {patient_id}...")
        
        def doctor_process():
            print("👨‍⚕️ Doctor: Acquiring PRESCRIPTION_LOCK...")
            self.deadlock_lock1.acquire()
            print("👨‍⚕️ Doctor: ✓ PRESCRIPTION_LOCK acquired")
            
            time.sleep(3)  # Simulate prescription writing
            
            print("👨‍⚕️ Doctor: Trying to acquire MEDICINE_LOCK...")
            self.deadlock_lock2.acquire()  # This will deadlock
            print("👨‍⚕️ Doctor: ✗ Should never reach here - DEADLOCK!")
            
        def pharmacist_process():
            time.sleep(1)  # Let doctor start first
            print("💊 Pharmacist: Acquiring MEDICINE_LOCK...")
            self.deadlock_lock2.acquire()
            print("💊 Pharmacist: ✓ MEDICINE_LOCK acquired")
            
            time.sleep(2)  # Simulate stock checking
            
            print("💊 Pharmacist: Trying to acquire PRESCRIPTION_LOCK...")
            self.deadlock_lock1.acquire()  # This will deadlock
            print("💊 Pharmacist: ✗ Should never reach here - DEADLOCK!")
            
        # Start threads
        threading.Thread(target=doctor_process, daemon=True).start()
        threading.Thread(target=pharmacist_process, daemon=True).start()
        
        return "Real deadlock simulation started!"

    def get_deadlock_explanation(self):
        """Get explanation of current deadlock"""
        if self.deadlock_active:
            return {
                'scenario': 'Doctor vs Pharmacist Deadlock',
                'description': 'Circular waiting for prescription and medicine locks',
                'process_a': 'Doctor - Writing prescription',
                'process_b': 'Pharmacist - Checking medicine stock',
                'resource_a': 'PRESCRIPTION_LOCK',
                'resource_b': 'MEDICINE_LOCK'
            }
        return None
    
    def simulate_deadlock(self):
        """Simulate deadlock scenario between two processes"""
        self.deadlock_active = True
        print("🚨 Starting deadlock simulation...")
        
        def process_a():
            thread_name = "Process-A"
            print(f"{thread_name}: Acquiring Lock 1...")
            self.deadlock_lock1.acquire()
            print(f"{thread_name}: ✓ Lock 1 acquired")
            
            time.sleep(2)  # Simulate work
            
            print(f"{thread_name}: Trying to acquire Lock 2... (This will cause deadlock)")
            # This will block forever since Process B has Lock 2
            self.deadlock_lock2.acquire()  
            print(f"{thread_name}: ✗ This should never print - DEADLOCK!")
            
        def process_b():
            thread_name = "Process-B" 
            print(f"{thread_name}: Acquiring Lock 2...")
            self.deadlock_lock2.acquire()
            print(f"{thread_name}: ✓ Lock 2 acquired")
            
            time.sleep(2)  # Simulate work
            
            print(f"{thread_name}: Trying to acquire Lock 1... (This will cause deadlock)")
            # This will block forever since Process A has Lock 1
            self.deadlock_lock1.acquire()
            print(f"{thread_name}: ✗ This should never print - DEADLOCK!")
            
        # Start both processes as daemon threads
        thread_a = threading.Thread(target=process_a, daemon=True, name="Deadlock-Process-A")
        thread_b = threading.Thread(target=process_b, daemon=True, name="Deadlock-Process-B")
        
        thread_a.start()
        thread_b.start()
        
        print("🔒 Deadlock simulation running - both processes are now stuck!")
        return "Deadlock simulation started between Process A and Process B"
    
    def resolve_deadlock(self):
        """Resolve deadlock by releasing locks"""
        self.deadlock_active = False
        print("🔓 Resolving deadlock...")
        
        locks_released = 0
        try:
            # Release locks to break deadlock
            if self.deadlock_lock1.locked():
                self.deadlock_lock1.release()
                locks_released += 1
                print("✓ Lock 1 released")
                
            if self.deadlock_lock2.locked():
                self.deadlock_lock2.release()
                locks_released += 1
                print("✓ Lock 2 released")
                
        except RuntimeError as e:
            print(f"⚠️  Lock release error: {e}")
        
        print(f"✅ Deadlock resolved - {locks_released} locks released")
        return f"Deadlock resolved by releasing {locks_released} locks"
    
    def get_sync_status(self):
        """Get current synchronization status"""
        status = {
            'patient_mutex_locked': self.patient_mutex.locked(),
            'medicine_mutex_locked': self.medicine_mutex.locked(),
            'nurse_semaphore_value': self.nurse_semaphore._value,
            'nurse_available_slots': self.nurse_semaphore._value,
            'nurse_total_slots': 2,
            'active_processes': self.active_processes.copy(),
            'nurse_sessions': self.nurse_sessions.copy(),
            'queue_length': len(self.process_queue),
            'deadlock_active': self.deadlock_active,
            'deadlock_lock1_locked': self.deadlock_lock1.locked(),
            'deadlock_lock2_locked': self.deadlock_lock2.locked(),
            'patient_monitoring_locks': {
                pid: {
                    'readers': info['readers'],
                    'monitoring_nurses': info['monitoring_nurses'].copy()
                } for pid, info in self.patient_monitoring_locks.items()
            }
        }
        return status
        
    def print_status(self):
        """Print current synchronization status for debugging"""
        status = self.get_sync_status()
        print("\n" + "="*50)
        print("🔄 SYNCHRONIZATION STATUS")
        print("="*50)
        print(f"🔒 Patient Mutex: {'LOCKED' if status['patient_mutex_locked'] else 'UNLOCKED'}")
        print(f"🔒 Medicine Mutex: {'LOCKED' if status['medicine_mutex_locked'] else 'UNLOCKED'}")
        print(f"🎯 Nurse Semaphore: {status['nurse_semaphore_value']}/2 slots available")
        print(f"👥 Active Processes: {len(status['active_processes'])}")
        print(f"📋 Process Queue: {status['queue_length']} waiting")
        print(f"🚨 Deadlock Active: {status['deadlock_active']}")
        print(f"🔑 Deadlock Lock1: {'LOCKED' if status['deadlock_lock1_locked'] else 'UNLOCKED'}")
        print(f"🔑 Deadlock Lock2: {'LOCKED' if status['deadlock_lock2_locked'] else 'UNLOCKED'}")
        
        if status['nurse_sessions']:
            print("\n👩‍⚕️ ACTIVE NURSE SESSIONS:")
            for nurse_id, session in status['nurse_sessions'].items():
                print(f"   - {nurse_id}: Monitoring {session.get('patient', 'Unknown')}")
        
        if status['active_processes']:
            print("\n⚙️ ACTIVE PROCESSES:")
            for proc_name, proc_info in status['active_processes'].items():
                print(f"   - {proc_name} ({proc_info.get('type', 'Unknown')}): {proc_info.get('status', 'Unknown')}")
        
        if status['patient_monitoring_locks']:
            print("\n📖 PATIENT MONITORING LOCKS:")
            for patient_id, lock_info in status['patient_monitoring_locks'].items():
                print(f"   - Patient {patient_id}: {lock_info['readers']} readers, Nurses: {lock_info['monitoring_nurses']}")
        
        print("="*50 + "\n")


# Test the sync manager
if __name__ == "__main__":
    print("Testing Sync Manager with Patient Monitoring Locks...")
    sm = SyncManager()
    sm.print_status()
    
    # Test patient monitoring locks
    print("\n--- Testing Patient Monitoring Locks ---")
    sm.acquire_patient_read_lock(123, "Nurse_Alice")
    sm.acquire_patient_read_lock(123, "Nurse_Bob")  # Multiple nurses can monitor same patient
    sm.acquire_patient_read_lock(456, "Nurse_Charlie")
    
    sm.print_status()
    
    # Test releasing locks
    print("\n--- Releasing Patient Locks ---")
    sm.release_patient_read_lock(123, "Nurse_Alice")
    sm.release_patient_read_lock(123, "Nurse_Bob")
    sm.release_patient_read_lock(456, "Nurse_Charlie")
    
    sm.print_status()
    
    # Test nurse semaphore
    print("\n--- Testing Nurse Semaphore ---")
    result1 = sm.acquire_nurse_slot("Nurse_Test1", "Patient_A")
    print(f"Nurse1 acquired: {result1}")
    
    result2 = sm.acquire_nurse_slot("Nurse_Test2", "Patient_B") 
    print(f"Nurse2 acquired: {result2}")
    
    result3 = sm.acquire_nurse_slot("Nurse_Test3", "Patient_C")
    print(f"Nurse3 acquired: {result3} (should be False)")
    
    sm.print_status()
    
    # Test releasing
    print("\n--- Releasing Slots ---")
    sm.release_nurse_slot("Nurse_Test1")
    sm.print_status()