# CPU Scheduler Simulator

A comprehensive desktop application demonstrating practical applications of data structures and algorithms in operating systems. This project simulates CPU scheduling mechanisms with real-time visualization, showcasing the implementation of fundamental computer science concepts including queues, priority queues, and time-slicing algorithms at the system level.

## Project Overview

This simulator demonstrates real-world applications of data structures in operating system design, specifically focusing on CPU scheduling—a critical component of process management. The implementation showcases advanced understanding of:

- **Queue data structures** (deque) for ready queue management
- **Priority-based scheduling** using heap-like structures
- **Multi-level feedback mechanisms** for dynamic process prioritization
- **Time complexity optimization** in scheduling decisions
- **System-level algorithmic thinking** for resource allocation

### Technical Highlights

- Low-level process state management
- Context switching simulation
- Discrete event simulation engine
- Real-time performance metrics calculation
- Efficient timeline data structure for execution tracking

## Features

### Scheduling Algorithms
- **FCFS** (First-Come, First-Served) - Non-preemptive queue-based
- **SJF** (Shortest Job First) - Non-preemptive, shortest burst time first
- **SRTF** (Shortest Remaining Time First) - Preemptive version of SJF
- **Round Robin** - Preemptive with configurable time quantum
- **Priority Scheduling** - Non-preemptive, based on process priority
- **MLFQ** (Multi-Level Feedback Queue) - 3 priority levels with automatic demotion

### UI Features
- **Modern Dark/Light Theme** - Toggle between themes from View menu
- **Interactive Gantt Chart** - Zoom with mouse wheel, hover for details
- **Real-time Animation** - Watch simulation progress step by step
- **Process Management** - Add, delete, and manage processes easily
- **Algorithm Comparison** - Compare all algorithms with one click
- **Import/Export** - Save and load process sets and results

### Sample Process Sets
Multiple pre-configured process sets for testing:
- Basic scenarios
- Staggered arrivals
- Priority testing
- Long jobs
- Many short jobs

## Requirements

- Python 3.x
- Tkinter (included with Python)

## Quick Start

```bash
# Test that everything works
python3 test_system.py

# Run the modern UI (recommended)
python3 gui.py

# Or run the original simple UI
python3 cpu_scheduler.py

# Or use the auto-launcher
python3 run.py
```

## Usage

### Adding Processes
1. Enter burst time, arrival time, and priority
2. Click "➕ Add" to add the process
3. Or select a sample set and click "Load"

### Running Simulations
- **▶ Run Full** - Complete simulation instantly
- **⏯ Animate** - Animated step-by-step execution
- **⏭ Step** - Manual step-through (advance one time unit)
- **📊 Compare All** - Run all algorithms and compare results

### Viewing Results
- Process table shows all metrics (waiting time, turnaround time, etc.)
- Gantt chart visualizes execution timeline
- Statistics panel shows performance metrics
- Ready queue display shows current queue state

### Import/Export
- **File → Import Processes** - Load process sets from JSON
- **File → Export Processes** - Save current processes to JSON
- **File → Export Results** - Save simulation results to CSV
- **File → Export Timeline** - Save execution timeline to JSON

### Theme
- **View → Toggle Theme** - Switch between dark and light modes

## MLFQ Behavior

The Multi-Level Feedback Queue uses 3 levels:
- **Q1**: Highest priority, Round Robin with small quantum (e.g., 2)
- **Q2**: Medium priority, Round Robin with larger quantum (e.g., 4)
- **Q3**: Lowest priority, FCFS

Processes start in Q1 and get demoted to lower queues if they use their full time quantum.

## Data Structures & Algorithms Implementation

### Core Data Structures
- **Deque (Double-ended Queue)**: Efficient O(1) operations for ready queue management
- **Priority Queue**: Custom implementation for priority-based scheduling
- **Process Control Block (PCB)**: Comprehensive process state management
- **Timeline Array**: Optimized execution history tracking

### Algorithm Implementations
Each scheduler demonstrates specific algorithmic concepts:
- **FCFS**: Simple queue operations (FIFO)
- **SJF/SRTF**: Greedy algorithms with sorting optimization
- **Round Robin**: Circular queue with time-slicing
- **Priority**: Heap-based priority queue operations
- **MLFQ**: Multi-level queue with dynamic priority adjustment

### Performance Characteristics
- **Time Complexity**: O(n log n) for most scheduling decisions
- **Space Complexity**: O(n) for process storage and queue management
- **Context Switch Overhead**: Accurately simulated and tracked

## Project Structure

- `gui.py` - Modern UI with all features
- `cpu_scheduler.py` - Core scheduling logic and base algorithms
- `schedulers.py` - Advanced scheduling algorithms (Priority, SJF, SRTF)
- `theme.py` - Professional UI theme system
- `utils.py` - Data management and algorithm comparison engine

## Educational Value

This project serves as a practical demonstration of:

1. **Operating Systems Concepts**
   - Process scheduling mechanisms
   - Context switching overhead
   - CPU utilization optimization
   - Response time vs. throughput tradeoffs

2. **Data Structures in Practice**
   - Queue operations in system software
   - Priority queue applications
   - Dynamic data structure management
   - Efficient state tracking

3. **Algorithm Analysis**
   - Comparative algorithm performance
   - Time/space complexity considerations
   - Real-world algorithm selection criteria
   - Performance metric evaluation

4. **System-Level Programming**
   - Discrete event simulation
   - Resource management
   - State machine implementation
   - Low-level optimization techniques

## Tips

- Hover over Gantt chart segments to see process details
- Use mouse wheel to zoom in/out on the timeline
- Adjust animation speed with the "Speed (ms)" field
- Compare algorithms to find the best one for your process set
- Export comparison results to analyze performance differences

## Technical Skills Demonstrated

- Advanced Python programming with OOP principles
- GUI development using Tkinter
- Algorithm design and optimization
- Data structure implementation and analysis
- System-level thinking and design patterns
- Performance profiling and comparison
- Clean code architecture and documentation
