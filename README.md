# CPU Scheduler Simulator

A desktop application that simulates different CPU scheduling algorithms with real-time visualization.

## What it does

Simulates three scheduling algorithms:
- **FCFS** (First-Come, First-Served)
- **Round Robin** with configurable time quantum
- **Multi-Level Feedback Queue** (3 priority levels)

Shows you how processes move through queues and displays a Gantt chart of execution.

## Requirements

- Python 3.x
- Tkinter (usually comes with Python)

## Running it

```bash
python3 cpu_scheduler.py
```

## Usage

1. Pick a scheduling algorithm from the dropdown
2. Add processes with their burst and arrival times
   - Or click "Load Sample Set" for quick testing
3. Set the time quantum if you're using RR or MLFQ
4. Either:
   - "Run Full Simulation" to see the complete result
   - "Step Simulation" to go through it one time unit at a time

The GUI shows:
- Process table with all the timing metrics
- Current state of ready queues
- Gantt chart timeline
- Statistics (avg waiting time, turnaround time, context switches)

## MLFQ behavior

The Multi-Level Feedback Queue uses 3 levels:
- Q1: Highest priority, RR with small quantum
- Q2: Medium priority, RR with larger quantum  
- Q3: Lowest priority, FCFS

Processes start in Q1 and get demoted if they use their full quantum.

## Notes

The simulation uses discrete time steps. Each time unit represents one CPU cycle.
