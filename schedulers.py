"""
Enhanced scheduler implementations with additional algorithms.
Adds Priority Scheduling and Shortest Job First (SJF).
"""

from collections import deque
from typing import List, Optional, Tuple
import sys
import os

# Import from cpu_scheduler
sys.path.insert(0, os.path.dirname(__file__))
from cpu_scheduler import Process, BaseScheduler


class PriorityScheduler(BaseScheduler):
    """Priority-based scheduler - non-preemptive."""
    
    def __init__(self, processes: List[Process]):
        super().__init__(processes)
        self.ready_queue = []
        self.process_index = 0
        self.current_process = None
        
    def step(self) -> Tuple[Optional[Process], List[Process], bool]:
        """Execute one time unit."""
        # Add newly arrived processes
        while self.process_index < len(self.processes):
            if self.processes[self.process_index].arrival_time <= self.current_time:
                self.ready_queue.append(self.processes[self.process_index])
                # Sort by priority (lower number = higher priority), then by arrival time
                self.ready_queue.sort(key=lambda p: (p.priority, p.arrival_time, p.pid))
                self.process_index += 1
            else:
                break
        
        # If no current process, get highest priority from queue
        if self.current_process is None or self.current_process.remaining_time == 0:
            if self.ready_queue:
                self.current_process = self.ready_queue.pop(0)
                self.record_context_switch(self.current_process.pid)
        
        # Execute current process
        if self.current_process and self.current_process.remaining_time > 0:
            self.current_process.remaining_time -= 1
            self.timeline.append((self.current_process.pid, self.current_time, self.current_time + 1))
            
            if self.current_process.remaining_time == 0:
                self.current_process.completion_time = self.current_time + 1
        
        self.current_time += 1
        
        is_complete = all(p.remaining_time == 0 for p in self.processes)
        
        return (self.current_process if self.current_process and self.current_process.remaining_time >= 0 else None,
                self.ready_queue[:], is_complete)
    
    def run_full(self):
        """Run the full simulation."""
        while not all(p.remaining_time == 0 for p in self.processes):
            self.step()
        self.calculate_metrics()


class SJFScheduler(BaseScheduler):
    """Shortest Job First (SJF) scheduler - non-preemptive."""
    
    def __init__(self, processes: List[Process]):
        super().__init__(processes)
        self.ready_queue = []
        self.process_index = 0
        self.current_process = None
        
    def step(self) -> Tuple[Optional[Process], List[Process], bool]:
        """Execute one time unit."""
        # Add newly arrived processes
        while self.process_index < len(self.processes):
            if self.processes[self.process_index].arrival_time <= self.current_time:
                self.ready_queue.append(self.processes[self.process_index])
                # Sort by burst time (shortest first), then by arrival time
                self.ready_queue.sort(key=lambda p: (p.burst_time, p.arrival_time, p.pid))
                self.process_index += 1
            else:
                break
        
        # If no current process, get shortest job from queue
        if self.current_process is None or self.current_process.remaining_time == 0:
            if self.ready_queue:
                self.current_process = self.ready_queue.pop(0)
                self.record_context_switch(self.current_process.pid)
        
        # Execute current process
        if self.current_process and self.current_process.remaining_time > 0:
            self.current_process.remaining_time -= 1
            self.timeline.append((self.current_process.pid, self.current_time, self.current_time + 1))
            
            if self.current_process.remaining_time == 0:
                self.current_process.completion_time = self.current_time + 1
        
        self.current_time += 1
        
        is_complete = all(p.remaining_time == 0 for p in self.processes)
        
        return (self.current_process if self.current_process and self.current_process.remaining_time >= 0 else None,
                self.ready_queue[:], is_complete)
    
    def run_full(self):
        """Run the full simulation."""
        while not all(p.remaining_time == 0 for p in self.processes):
            self.step()
        self.calculate_metrics()


class SRTFScheduler(BaseScheduler):
    """Shortest Remaining Time First (SRTF) scheduler - preemptive version of SJF."""
    
    def __init__(self, processes: List[Process]):
        super().__init__(processes)
        self.ready_queue = []
        self.process_index = 0
        self.current_process = None
        
    def step(self) -> Tuple[Optional[Process], List[Process], bool]:
        """Execute one time unit."""
        # Add newly arrived processes
        while self.process_index < len(self.processes):
            if self.processes[self.process_index].arrival_time <= self.current_time:
                self.ready_queue.append(self.processes[self.process_index])
                self.process_index += 1
            else:
                break
        
        # If current process exists and not finished, add back to queue
        if self.current_process and self.current_process.remaining_time > 0:
            self.ready_queue.append(self.current_process)
        
        # Select process with shortest remaining time
        if self.ready_queue:
            self.ready_queue.sort(key=lambda p: (p.remaining_time, p.arrival_time, p.pid))
            new_process = self.ready_queue.pop(0)
            
            if self.current_process is None or new_process.pid != self.current_process.pid:
                self.record_context_switch(new_process.pid)
            
            self.current_process = new_process
        
        # Execute current process
        if self.current_process and self.current_process.remaining_time > 0:
            self.current_process.remaining_time -= 1
            self.timeline.append((self.current_process.pid, self.current_time, self.current_time + 1))
            
            if self.current_process.remaining_time == 0:
                self.current_process.completion_time = self.current_time + 1
                self.current_process = None
        
        self.current_time += 1
        
        is_complete = all(p.remaining_time == 0 for p in self.processes)
        
        return (self.current_process if self.current_process and self.current_process.remaining_time > 0 else None,
                self.ready_queue[:], is_complete)
    
    def run_full(self):
        """Run the full simulation."""
        while not all(p.remaining_time == 0 for p in self.processes):
            self.step()
        self.calculate_metrics()
