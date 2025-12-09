# Quick Start Guide

## Installation

1. Clone or download this repository
2. Make sure Python 3.x is installed
3. Tkinter should come with Python (if not, install python3-tk)

## Running the Application

### Option 1: Modern UI (Recommended)
```bash
python3 gui.py
```

### Option 2: Simple UI
```bash
python3 cpu_scheduler.py
```

### Option 3: Using the Launcher
```bash
python3 run.py
```

## First Time Usage

### Step 1: Add Processes
Choose one of these methods:

**Method A: Add manually**
1. Enter Burst Time (e.g., 5)
2. Enter Arrival Time (e.g., 0)
3. Enter Priority (e.g., 1)
4. Click "➕ Add"

**Method B: Load a sample**
1. Select a sample from the "Sample:" dropdown (e.g., "Basic")
2. Click "Load"

### Step 2: Choose Algorithm
Click the "Algorithm:" dropdown and select:
- FCFS - Simple first-come-first-served
- SJF - Shortest job first
- SRTF - Shortest remaining time (preemptive)
- Round Robin - Time-sliced execution
- Priority - Based on priority values
- MLFQ - Multi-level feedback queue

### Step 3: Configure Settings (if needed)
- For Round Robin or MLFQ: Set "Time Quantum" (default: 2)
- For animation: Set "Speed (ms)" (default: 500)

### Step 4: Run Simulation
Choose how to run:

**▶ Run Full** - Instant complete simulation
- Best for: Quick results
- Shows: Final statistics and timeline

**⏯ Animate** - Step-by-step animation
- Best for: Understanding the algorithm
- Shows: Real-time process execution
- You can watch processes move through queues

**⏭ Step** - Manual control
- Best for: Learning and debugging
- Shows: One time unit at a time
- Click repeatedly to advance

### Step 5: View Results
After simulation:
- **Process Table**: Shows all timing metrics
- **Gantt Chart**: Visual execution timeline
- **Statistics**: Performance metrics
- **Ready Queues**: Queue states during execution

## Example Scenarios

### Scenario 1: Compare FCFS vs Round Robin
```
1. Load "Basic" sample
2. Select "FCFS", click "▶ Run Full"
3. Note the average waiting time
4. Click "⏹ Reset"
5. Select "Round Robin", set quantum to 2
6. Click "▶ Run Full"
7. Compare the results
```

### Scenario 2: Understanding MLFQ
```
1. Load "Priority Test" sample
2. Select "MLFQ"
3. Click "⏯ Animate" (set speed to 200 for faster animation)
4. Watch how processes move between Q1, Q2, and Q3
5. Notice how processes get demoted after using their quantum
```

### Scenario 3: Find Best Algorithm
```
1. Load "Staggered Arrivals" sample
2. Click "📊 Compare All"
3. Wait for comparison to complete
4. View comparison window showing all metrics
5. See which algorithm performs best
```

## Understanding the Display

### Process Table Columns
- **PID**: Process ID (P1, P2, etc.)
- **Arrival**: When process enters system
- **Burst**: Total CPU time needed
- **Priority**: Priority level (1 = highest)
- **Remaining**: CPU time left
- **Queue**: Current queue (for MLFQ)
- **Completion**: When process finished
- **Waiting**: Time spent waiting
- **Turnaround**: Total time in system

### Statistics Explained
- **Avg Waiting Time**: Average time processes wait in queue
  - Lower is better
  - Measures scheduling efficiency
  
- **Avg Turnaround Time**: Average total time from arrival to completion
  - Lower is better
  - Measures user experience
  
- **Total Simulation Time**: Total time to complete all processes
  - Lower is better for throughput
  
- **Context Switches**: Number of times CPU switched between processes
  - Lower reduces overhead
  - But too low might mean poor fairness

### Gantt Chart
- Each colored block represents a process running
- Hover over blocks to see details
- X-axis shows time progression
- Use mouse wheel to zoom in/out

## Tips for Best Results

1. **Start Simple**: Begin with FCFS and small process sets
2. **Use Samples**: Pre-made samples are great for learning
3. **Animate First**: Use animation to understand before comparing
4. **Export Data**: Save interesting scenarios for future reference
5. **Compare**: Use comparison feature to find optimal algorithm
6. **Adjust Quantum**: Try different time quantum values for RR/MLFQ

## Common Use Cases

### For Students
- Understanding CPU scheduling concepts
- Comparing algorithm performance
- Visualizing process execution
- Homework and assignments

### For Teachers
- Demonstrating scheduling algorithms
- Creating custom scenarios
- Exporting results for presentations
- Interactive classroom demos

### For Researchers
- Testing scheduling scenarios
- Collecting performance data
- Algorithm comparison studies
- Export data for analysis

## Troubleshooting

### Application won't start
- Check Python version: `python3 --version` (needs 3.x)
- Install Tkinter: `sudo apt-get install python3-tk` (Ubuntu/Debian)

### Simulation seems wrong
- Verify input values are correct
- Check arrival times are non-negative
- Make sure burst times are positive
- Try resetting and running again

### Animation too fast/slow
- Adjust "Speed (ms)" value
- Lower = faster, higher = slower
- Try 200 for fast, 1000 for slow

### Can't see full Gantt chart
- Use mouse wheel to zoom out
- Resize window to be wider
- Check if simulation completed

## Next Steps

After getting comfortable with basics:
1. Create custom process sets
2. Export and share scenarios
3. Try all algorithms to understand differences
4. Experiment with different quantum values
5. Compare results across different scenarios
6. Export data for further analysis

## Need Help?

Check the following files:
- `README.md` - Complete feature list
- `FEATURES.md` - Detailed feature documentation
- Code comments - Implementation details
