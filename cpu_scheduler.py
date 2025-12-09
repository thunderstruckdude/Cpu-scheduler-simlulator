"""
You are implementing a **CPU Scheduling Simulator with a simple GUI and visualization**.

Language & libraries:
- Use **Python 3**.
- Use **Tkinter** for the GUI (no external GUI frameworks).
- You may use Python's standard library only (collections.deque is allowed).

Overall goal:
Build a small desktop app that simulates **modern-ish CPU scheduling** with:
- **FCFS**
- **Round Robin (RR)**
- **Multi-Level Feedback Queue (MLFQ)**

It should:
- Show how processes move through ready queues over simulated time.
- Visualize which process is running at each time slice (a basic Gantt chart style bar or timeline).
- Have a clean but simple UI (not ugly, not overly complex).
"""

import tkinter as tk
from tkinter import ttk, messagebox
from collections import deque
from typing import List, Dict, Tuple, Optional
import random


# ============================================================================
# Process Class
# ============================================================================

class Process:
    """Represents a process in the CPU scheduling simulator."""
    
    def __init__(self, pid: int, burst_time: int, arrival_time: int = 0, priority: int = 0):
        self.pid = pid
        self.burst_time = burst_time
        self.remaining_time = burst_time
        self.arrival_time = arrival_time
        self.priority = priority
        self.completion_time = 0
        self.waiting_time = 0
        self.turnaround_time = 0
        self.current_queue = 0  # For MLFQ: 0=Q1, 1=Q2, 2=Q3
        
    def reset(self):
        """Reset runtime fields for re-simulation."""
        self.remaining_time = self.burst_time
        self.completion_time = 0
        self.waiting_time = 0
        self.turnaround_time = 0
        self.current_queue = 0
        
    def __repr__(self):
        return f"P{self.pid}"


# ============================================================================
# Base Scheduler Class
# ============================================================================

class BaseScheduler:
    """Base class for all schedulers."""
    
    def __init__(self, processes: List[Process]):
        self.processes = [Process(p.pid, p.burst_time, p.arrival_time, p.priority) 
                         for p in processes]
        self.current_time = 0
        self.timeline = []  # List of (pid, start_time, end_time)
        self.context_switches = 0
        self.last_pid = None
        
    def reset(self):
        """Reset scheduler state."""
        self.current_time = 0
        self.timeline = []
        self.context_switches = 0
        self.last_pid = None
        for p in self.processes:
            p.reset()
    
    def calculate_metrics(self):
        """Calculate waiting time and turnaround time for all processes."""
        for p in self.processes:
            p.turnaround_time = p.completion_time - p.arrival_time
            p.waiting_time = p.turnaround_time - p.burst_time
    
    def get_statistics(self) -> Dict:
        """Return simulation statistics."""
        if not self.processes:
            return {
                'avg_waiting_time': 0,
                'avg_turnaround_time': 0,
                'total_time': 0,
                'context_switches': 0
            }
        
        avg_waiting = sum(p.waiting_time for p in self.processes) / len(self.processes)
        avg_turnaround = sum(p.turnaround_time for p in self.processes) / len(self.processes)
        
        return {
            'avg_waiting_time': avg_waiting,
            'avg_turnaround_time': avg_turnaround,
            'total_time': self.current_time,
            'context_switches': self.context_switches
        }
    
    def record_context_switch(self, new_pid):
        """Record a context switch if PID changed."""
        if self.last_pid is not None and self.last_pid != new_pid:
            self.context_switches += 1
        self.last_pid = new_pid


# ============================================================================
# FCFS Scheduler
# ============================================================================

class FCFSScheduler(BaseScheduler):
    """First-Come, First-Served (FCFS) scheduler - non-preemptive."""
    
    def __init__(self, processes: List[Process]):
        super().__init__(processes)
        # Sort by arrival time, then by PID
        self.processes.sort(key=lambda p: (p.arrival_time, p.pid))
        self.ready_queue = deque()
        self.process_index = 0
        self.current_process = None
        
    def step(self) -> Tuple[Optional[Process], List[Process], bool]:
        """Execute one time unit. Returns (running_process, ready_queue, is_complete)."""
        # Add newly arrived processes
        while self.process_index < len(self.processes):
            if self.processes[self.process_index].arrival_time <= self.current_time:
                self.ready_queue.append(self.processes[self.process_index])
                self.process_index += 1
            else:
                break
        
        # If no current process, get next from queue
        if self.current_process is None or self.current_process.remaining_time == 0:
            if self.ready_queue:
                self.current_process = self.ready_queue.popleft()
                self.record_context_switch(self.current_process.pid)
        
        # Execute current process
        if self.current_process and self.current_process.remaining_time > 0:
            self.current_process.remaining_time -= 1
            self.timeline.append((self.current_process.pid, self.current_time, self.current_time + 1))
            
            if self.current_process.remaining_time == 0:
                self.current_process.completion_time = self.current_time + 1
        
        self.current_time += 1
        
        # Check if complete
        is_complete = all(p.remaining_time == 0 for p in self.processes)
        
        return (self.current_process if self.current_process and self.current_process.remaining_time >= 0 else None,
                list(self.ready_queue), is_complete)
    
    def run_full(self):
        """Run the full simulation."""
        while not all(p.remaining_time == 0 for p in self.processes):
            self.step()
        self.calculate_metrics()


# ============================================================================
# Round Robin Scheduler
# ============================================================================

class RRScheduler(BaseScheduler):
    """Round Robin scheduler - preemptive with time quantum."""
    
    def __init__(self, processes: List[Process], quantum: int = 2):
        super().__init__(processes)
        self.quantum = quantum
        self.ready_queue = deque()
        self.process_index = 0
        self.current_process = None
        self.time_slice_remaining = 0
        
    def step(self) -> Tuple[Optional[Process], List[Process], bool]:
        """Execute one time unit. Returns (running_process, ready_queue, is_complete)."""
        # Add newly arrived processes to the queue
        while self.process_index < len(self.processes):
            if self.processes[self.process_index].arrival_time <= self.current_time:
                self.ready_queue.append(self.processes[self.process_index])
                self.process_index += 1
            else:
                break
        
        # If time slice expired or no current process, get next from queue
        if self.current_process is None or self.time_slice_remaining == 0:
            # Re-queue current process if it still has work
            if self.current_process and self.current_process.remaining_time > 0:
                self.ready_queue.append(self.current_process)
            
            if self.ready_queue:
                self.current_process = self.ready_queue.popleft()
                self.record_context_switch(self.current_process.pid)
                self.time_slice_remaining = self.quantum
            else:
                self.current_process = None
                self.time_slice_remaining = 0
        
        # Execute current process
        if self.current_process and self.current_process.remaining_time > 0:
            self.current_process.remaining_time -= 1
            self.time_slice_remaining -= 1
            self.timeline.append((self.current_process.pid, self.current_time, self.current_time + 1))
            
            if self.current_process.remaining_time == 0:
                self.current_process.completion_time = self.current_time + 1
                self.time_slice_remaining = 0  # Force getting next process
        
        self.current_time += 1
        
        # Check if complete
        is_complete = all(p.remaining_time == 0 for p in self.processes)
        
        return (self.current_process if self.current_process and self.current_process.remaining_time > 0 else None,
                list(self.ready_queue), is_complete)
    
    def run_full(self):
        """Run the full simulation."""
        while not all(p.remaining_time == 0 for p in self.processes):
            self.step()
        self.calculate_metrics()


# ============================================================================
# Multi-Level Feedback Queue Scheduler
# ============================================================================

class MLFQScheduler(BaseScheduler):
    """Multi-Level Feedback Queue scheduler with 3 priority levels."""
    
    def __init__(self, processes: List[Process], q1_quantum: int = 2, q2_quantum: int = 4):
        super().__init__(processes)
        self.q1_quantum = q1_quantum
        self.q2_quantum = q2_quantum
        # Three priority queues
        self.queue1 = deque()  # Highest priority, RR with q1_quantum
        self.queue2 = deque()  # Medium priority, RR with q2_quantum
        self.queue3 = deque()  # Lowest priority, FCFS
        self.process_index = 0
        self.current_process = None
        self.time_slice_remaining = 0
        self.current_queue_level = None
        
    def step(self) -> Tuple[Optional[Process], List[List[Process]], bool]:
        """Execute one time unit. Returns (running_process, [q1, q2, q3], is_complete)."""
        # Add newly arrived processes to Q1
        while self.process_index < len(self.processes):
            if self.processes[self.process_index].arrival_time <= self.current_time:
                p = self.processes[self.process_index]
                p.current_queue = 0
                self.queue1.append(p)
                self.process_index += 1
            else:
                break
        
        # If time slice expired or no current process, get next from highest priority queue
        if self.current_process is None or self.time_slice_remaining == 0:
            # Handle demotion if current process used full quantum
            if self.current_process and self.current_process.remaining_time > 0:
                if self.current_queue_level == 0:
                    # Demote from Q1 to Q2
                    self.current_process.current_queue = 1
                    self.queue2.append(self.current_process)
                elif self.current_queue_level == 1:
                    # Demote from Q2 to Q3
                    self.current_process.current_queue = 2
                    self.queue3.append(self.current_process)
                elif self.current_queue_level == 2:
                    # Stay in Q3 (FCFS)
                    self.queue3.append(self.current_process)
            
            # Select next process from highest priority non-empty queue
            self.current_process = None
            if self.queue1:
                self.current_process = self.queue1.popleft()
                self.current_queue_level = 0
                self.time_slice_remaining = self.q1_quantum
            elif self.queue2:
                self.current_process = self.queue2.popleft()
                self.current_queue_level = 1
                self.time_slice_remaining = self.q2_quantum
            elif self.queue3:
                self.current_process = self.queue3.popleft()
                self.current_queue_level = 2
                self.time_slice_remaining = float('inf')  # FCFS, no quantum limit
            
            if self.current_process:
                self.record_context_switch(self.current_process.pid)
        
        # Execute current process
        if self.current_process and self.current_process.remaining_time > 0:
            self.current_process.remaining_time -= 1
            if self.time_slice_remaining != float('inf'):
                self.time_slice_remaining -= 1
            self.timeline.append((self.current_process.pid, self.current_time, self.current_time + 1))
            
            if self.current_process.remaining_time == 0:
                self.current_process.completion_time = self.current_time + 1
                self.time_slice_remaining = 0  # Force getting next process
        
        self.current_time += 1
        
        # Check if complete
        is_complete = all(p.remaining_time == 0 for p in self.processes)
        
        return (self.current_process if self.current_process and self.current_process.remaining_time > 0 else None,
                [list(self.queue1), list(self.queue2), list(self.queue3)], is_complete)
    
    def run_full(self):
        """Run the full simulation."""
        while not all(p.remaining_time == 0 for p in self.processes):
            self.step()
        self.calculate_metrics()


# ============================================================================
# GUI Application
# ============================================================================

class CPUSchedulerApp:
    """Main GUI application for CPU scheduling simulator."""
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("CPU Scheduling Simulator - FCFS / RR / MLFQ")
        self.root.geometry("1200x800")
        
        # Data
        self.processes = []
        self.next_pid = 1
        self.scheduler = None
        self.is_running = False
        self.colors = {}  # PID -> color mapping
        
        # Create GUI
        self._create_gui()
        
    def _create_gui(self):
        """Create the main GUI layout."""
        # Top Control Panel
        control_frame = ttk.LabelFrame(self.root, text="Controls", padding=10)
        control_frame.pack(side=tk.TOP, fill=tk.X, padx=10, pady=5)
        
        # Algorithm selection
        ttk.Label(control_frame, text="Algorithm:").grid(row=0, column=0, padx=5)
        self.algo_var = tk.StringVar(value="FCFS")
        algo_menu = ttk.Combobox(control_frame, textvariable=self.algo_var, 
                                 values=["FCFS", "Round Robin", "MLFQ"], state="readonly", width=15)
        algo_menu.grid(row=0, column=1, padx=5)
        algo_menu.bind("<<ComboboxSelected>>", self._on_algo_change)
        
        # Quantum input
        ttk.Label(control_frame, text="Time Quantum:").grid(row=0, column=2, padx=5)
        self.quantum_var = tk.StringVar(value="2")
        self.quantum_entry = ttk.Entry(control_frame, textvariable=self.quantum_var, width=5)
        self.quantum_entry.grid(row=0, column=3, padx=5)
        
        # Process input
        ttk.Label(control_frame, text="Burst Time:").grid(row=1, column=0, padx=5)
        self.burst_var = tk.StringVar()
        ttk.Entry(control_frame, textvariable=self.burst_var, width=10).grid(row=1, column=1, padx=5)
        
        ttk.Label(control_frame, text="Arrival Time:").grid(row=1, column=2, padx=5)
        self.arrival_var = tk.StringVar(value="0")
        ttk.Entry(control_frame, textvariable=self.arrival_var, width=10).grid(row=1, column=3, padx=5)
        
        # Buttons
        ttk.Button(control_frame, text="Add Process", command=self._add_process).grid(row=1, column=4, padx=5)
        ttk.Button(control_frame, text="Load Sample Set", command=self._load_sample).grid(row=1, column=5, padx=5)
        
        ttk.Button(control_frame, text="Run Full Simulation", command=self._run_full).grid(row=0, column=4, padx=5)
        ttk.Button(control_frame, text="Step Simulation", command=self._step_simulation).grid(row=0, column=5, padx=5)
        ttk.Button(control_frame, text="Reset", command=self._reset).grid(row=0, column=6, padx=5)
        
        # Main content area
        content_frame = ttk.Frame(self.root)
        content_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Left: Process Table
        left_frame = ttk.LabelFrame(content_frame, text="Process Table", padding=10)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        
        columns = ("PID", "Arrival", "Burst", "Remaining", "Queue", "Completion", "Waiting", "Turnaround")
        self.process_tree = ttk.Treeview(left_frame, columns=columns, show="headings", height=15)
        
        for col in columns:
            self.process_tree.heading(col, text=col)
            self.process_tree.column(col, width=80)
        
        scrollbar = ttk.Scrollbar(left_frame, orient=tk.VERTICAL, command=self.process_tree.yview)
        self.process_tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.process_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Right: Queue Visualization
        right_frame = ttk.LabelFrame(content_frame, text="Ready Queue Visualization", padding=10)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=False, padx=(5, 0))
        right_frame.config(width=250)
        
        # Current time and running process
        self.time_label = ttk.Label(right_frame, text="Time: 0", font=("Arial", 12, "bold"))
        self.time_label.pack(pady=5)
        
        self.running_label = ttk.Label(right_frame, text="Running: CPU Idle", font=("Arial", 10))
        self.running_label.pack(pady=5)
        
        # Queue displays
        self.queue_frame = ttk.Frame(right_frame)
        self.queue_frame.pack(fill=tk.BOTH, expand=True)
        
        self._create_queue_display()
        
        # Bottom: Timeline and Statistics
        bottom_frame = ttk.Frame(self.root)
        bottom_frame.pack(side=tk.BOTTOM, fill=tk.BOTH, expand=False, padx=10, pady=5)
        
        # Timeline
        timeline_frame = ttk.LabelFrame(bottom_frame, text="Timeline / Gantt Chart", padding=10)
        timeline_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        
        self.canvas = tk.Canvas(timeline_frame, height=100, bg="white")
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
        # Statistics
        stats_frame = ttk.LabelFrame(bottom_frame, text="Statistics", padding=10)
        stats_frame.pack(side=tk.BOTTOM, fill=tk.X)
        
        self.stats_label = ttk.Label(stats_frame, text="No simulation run yet", font=("Arial", 10))
        self.stats_label.pack()
    
    def _create_queue_display(self):
        """Create queue display based on selected algorithm."""
        # Clear existing widgets
        for widget in self.queue_frame.winfo_children():
            widget.destroy()
        
        algo = self.algo_var.get()
        
        if algo == "MLFQ":
            # Three queues for MLFQ
            ttk.Label(self.queue_frame, text="Q1 (Highest Priority)", 
                     font=("Arial", 9, "bold")).pack(pady=2)
            self.queue1_text = tk.Text(self.queue_frame, height=3, width=30, state='disabled')
            self.queue1_text.pack(pady=2)
            
            ttk.Label(self.queue_frame, text="Q2 (Medium Priority)", 
                     font=("Arial", 9, "bold")).pack(pady=2)
            self.queue2_text = tk.Text(self.queue_frame, height=3, width=30, state='disabled')
            self.queue2_text.pack(pady=2)
            
            ttk.Label(self.queue_frame, text="Q3 (Lowest Priority - FCFS)", 
                     font=("Arial", 9, "bold")).pack(pady=2)
            self.queue3_text = tk.Text(self.queue_frame, height=3, width=30, state='disabled')
            self.queue3_text.pack(pady=2)
        else:
            # Single queue for FCFS and RR
            ttk.Label(self.queue_frame, text="Ready Queue", 
                     font=("Arial", 9, "bold")).pack(pady=2)
            self.queue1_text = tk.Text(self.queue_frame, height=10, width=30, state='disabled')
            self.queue1_text.pack(pady=2)
    
    def _on_algo_change(self, event=None):
        """Handle algorithm selection change."""
        self._create_queue_display()
    
    def _add_process(self):
        """Add a new process to the list."""
        try:
            burst = int(self.burst_var.get())
            arrival = int(self.arrival_var.get())
            
            if burst <= 0:
                messagebox.showerror("Error", "Burst time must be positive!")
                return
            if arrival < 0:
                messagebox.showerror("Error", "Arrival time cannot be negative!")
                return
            
            process = Process(self.next_pid, burst, arrival)
            self.processes.append(process)
            self.next_pid += 1
            
            # Assign color
            self.colors[process.pid] = self._generate_color(process.pid)
            
            self._update_process_table()
            
            # Clear inputs
            self.burst_var.set("")
            self.arrival_var.set("0")
            
        except ValueError:
            messagebox.showerror("Error", "Please enter valid numbers!")
    
    def _load_sample(self):
        """Load sample processes for testing."""
        self.processes = [
            Process(1, 5, 0),
            Process(2, 3, 1),
            Process(3, 8, 2),
            Process(4, 6, 3),
        ]
        self.next_pid = 5
        
        for p in self.processes:
            self.colors[p.pid] = self._generate_color(p.pid)
        
        self._update_process_table()
    
    def _reset(self):
        """Reset everything."""
        self.processes = []
        self.next_pid = 1
        self.scheduler = None
        self.is_running = False
        self.colors = {}
        
        self._update_process_table()
        self._update_queue_display([])
        self._update_timeline()
        self._update_statistics({})
        self.time_label.config(text="Time: 0")
        self.running_label.config(text="Running: CPU Idle")
    
    def _run_full(self):
        """Run the full simulation."""
        if not self.processes:
            messagebox.showerror("Error", "Please add processes first!")
            return
        
        algo = self.algo_var.get()
        
        try:
            if algo == "Round Robin" or algo == "MLFQ":
                quantum = int(self.quantum_var.get())
                if quantum <= 0:
                    messagebox.showerror("Error", "Time quantum must be positive!")
                    return
            else:
                quantum = 2
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid time quantum!")
            return
        
        # Create scheduler
        if algo == "FCFS":
            self.scheduler = FCFSScheduler(self.processes)
        elif algo == "Round Robin":
            self.scheduler = RRScheduler(self.processes, quantum)
        else:  # MLFQ
            self.scheduler = MLFQScheduler(self.processes, quantum, quantum * 2)
        
        # Run full simulation
        self.scheduler.run_full()
        
        # Update displays
        self._update_process_table()
        self._update_timeline()
        self._update_statistics(self.scheduler.get_statistics())
        self.time_label.config(text=f"Time: {self.scheduler.current_time}")
        self.running_label.config(text="Running: Complete")
        
        # Update queues (all empty at end)
        if algo == "MLFQ":
            self._update_queue_display([[], [], []])
        else:
            self._update_queue_display([])
    
    def _step_simulation(self):
        """Step through the simulation one time unit."""
        if not self.processes:
            messagebox.showerror("Error", "Please add processes first!")
            return
        
        algo = self.algo_var.get()
        
        # Initialize scheduler if needed
        if not self.scheduler:
            try:
                if algo == "Round Robin" or algo == "MLFQ":
                    quantum = int(self.quantum_var.get())
                    if quantum <= 0:
                        messagebox.showerror("Error", "Time quantum must be positive!")
                        return
                else:
                    quantum = 2
            except ValueError:
                messagebox.showerror("Error", "Please enter a valid time quantum!")
                return
            
            if algo == "FCFS":
                self.scheduler = FCFSScheduler(self.processes)
            elif algo == "Round Robin":
                self.scheduler = RRScheduler(self.processes, quantum)
            else:  # MLFQ
                self.scheduler = MLFQScheduler(self.processes, quantum, quantum * 2)
            
            self.is_running = True
        
        # Step
        if algo == "MLFQ":
            running, queues, is_complete = self.scheduler.step()
            self._update_queue_display(queues)
        else:
            running, queue, is_complete = self.scheduler.step()
            self._update_queue_display(queue)
        
        # Update displays
        self._update_process_table()
        self._update_timeline()
        self.time_label.config(text=f"Time: {self.scheduler.current_time}")
        
        if running:
            self.running_label.config(text=f"Running: P{running.pid}")
        else:
            self.running_label.config(text="Running: CPU Idle")
        
        # Check if complete
        if is_complete:
            self.scheduler.calculate_metrics()
            self._update_statistics(self.scheduler.get_statistics())
            self.running_label.config(text="Running: Complete")
            messagebox.showinfo("Simulation Complete", "All processes have finished!")
            self.is_running = False
    
    def _update_process_table(self):
        """Update the process table display."""
        self.process_tree.delete(*self.process_tree.get_children())
        
        processes_to_show = self.scheduler.processes if self.scheduler else self.processes
        
        for p in processes_to_show:
            queue_info = "-"
            if self.algo_var.get() == "MLFQ" and self.scheduler:
                queue_info = f"Q{p.current_queue + 1}"
            
            self.process_tree.insert("", tk.END, values=(
                f"P{p.pid}",
                p.arrival_time,
                p.burst_time,
                p.remaining_time,
                queue_info,
                p.completion_time if p.completion_time > 0 else "-",
                p.waiting_time if p.completion_time > 0 else "-",
                p.turnaround_time if p.completion_time > 0 else "-"
            ))
    
    def _update_queue_display(self, queues):
        """Update the ready queue display."""
        algo = self.algo_var.get()
        
        if algo == "MLFQ":
            if len(queues) == 3:
                self._update_text_widget(self.queue1_text, 
                    ", ".join([str(p) for p in queues[0]]) if queues[0] else "Empty")
                self._update_text_widget(self.queue2_text, 
                    ", ".join([str(p) for p in queues[1]]) if queues[1] else "Empty")
                self._update_text_widget(self.queue3_text, 
                    ", ".join([str(p) for p in queues[2]]) if queues[2] else "Empty")
        else:
            self._update_text_widget(self.queue1_text, 
                ", ".join([str(p) for p in queues]) if queues else "Empty")
    
    def _update_text_widget(self, widget, text):
        """Update a text widget with new content."""
        widget.config(state='normal')
        widget.delete(1.0, tk.END)
        widget.insert(1.0, text)
        widget.config(state='disabled')
    
    def _update_timeline(self):
        """Update the Gantt chart timeline."""
        self.canvas.delete("all")
        
        if not self.scheduler or not self.scheduler.timeline:
            return
        
        # Calculate dimensions
        canvas_width = self.canvas.winfo_width()
        canvas_height = self.canvas.winfo_height()
        
        if canvas_width <= 1:  # Canvas not yet rendered
            canvas_width = 800
        if canvas_height <= 1:
            canvas_height = 100
        
        total_time = self.scheduler.current_time
        if total_time == 0:
            return
        
        # Draw timeline
        bar_height = 40
        y_start = (canvas_height - bar_height) // 2
        scale = (canvas_width - 40) / total_time
        
        # Merge consecutive segments of same process
        merged = []
        for pid, start, end in self.scheduler.timeline:
            if merged and merged[-1][0] == pid and merged[-1][2] == start:
                merged[-1] = (pid, merged[-1][1], end)
            else:
                merged.append((pid, start, end))
        
        # Draw segments
        for pid, start, end in merged:
            x1 = 20 + start * scale
            x2 = 20 + end * scale
            
            color = self.colors.get(pid, "#cccccc")
            
            self.canvas.create_rectangle(x1, y_start, x2, y_start + bar_height,
                                        fill=color, outline="black", width=1)
            
            # Add label
            label_x = (x1 + x2) / 2
            self.canvas.create_text(label_x, y_start + bar_height / 2,
                                   text=f"P{pid}", font=("Arial", 9, "bold"))
        
        # Draw time axis
        axis_y = y_start + bar_height + 20
        self.canvas.create_line(20, axis_y, canvas_width - 20, axis_y, arrow=tk.LAST)
        
        # Time markers
        step = max(1, total_time // 10)
        for t in range(0, total_time + 1, step):
            x = 20 + t * scale
            self.canvas.create_line(x, axis_y - 5, x, axis_y + 5)
            self.canvas.create_text(x, axis_y + 15, text=str(t), font=("Arial", 8))
    
    def _update_statistics(self, stats):
        """Update the statistics display."""
        if not stats:
            self.stats_label.config(text="No simulation run yet")
        else:
            text = (f"Average Waiting Time: {stats['avg_waiting_time']:.2f}  |  "
                   f"Average Turnaround Time: {stats['avg_turnaround_time']:.2f}  |  "
                   f"Total Simulation Time: {stats['total_time']}  |  "
                   f"Context Switches: {stats['context_switches']}")
            self.stats_label.config(text=text)
    
    def _generate_color(self, pid):
        """Generate a consistent color for a PID."""
        random.seed(pid)
        hue = (pid * 137.508) % 360  # Golden angle for good distribution
        # Convert HSV to RGB (simple approximation)
        h = hue / 60
        i = int(h)
        f = h - i
        
        colors_list = [
            "#FF6B6B", "#4ECDC4", "#45B7D1", "#FFA07A", "#98D8C8",
            "#F7DC6F", "#BB8FCE", "#85C1E2", "#F8B739", "#52B788"
        ]
        
        return colors_list[pid % len(colors_list)]
    
    def run(self):
        """Start the GUI event loop."""
        self.root.mainloop()


# ============================================================================
# Main Entry Point
# ============================================================================

if __name__ == "__main__":
    app = CPUSchedulerApp()
    app.run()
