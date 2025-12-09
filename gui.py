"""
Modern CPU Scheduling Simulator with enhanced UI and features.
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from collections import deque
from typing import List, Dict, Tuple, Optional
import json

# Import modules
from cpu_scheduler import Process, FCFSScheduler, RRScheduler, MLFQScheduler
from schedulers import PriorityScheduler, SJFScheduler, SRTFScheduler
from theme import ModernTheme, ToolTip
from utils import DataManager, ComparisonEngine, generate_sample_sets


class ModernGanttChart:
    """Enhanced Gantt chart visualization with tooltips and zoom."""
    
    def __init__(self, canvas, theme):
        self.canvas = canvas
        self.theme = theme
        self.timeline_data = []
        self.zoom_level = 1.0
        self.tooltip_id = None
        
        # Bind mouse events
        self.canvas.bind('<Motion>', self._on_mouse_move)
        self.canvas.bind('<Leave>', self._hide_canvas_tooltip)
        self.canvas.bind('<MouseWheel>', self._on_mousewheel)
    
    def draw(self, timeline, current_time):
        """Draw the Gantt chart with timeline data."""
        self.canvas.delete("all")
        self.timeline_data = timeline
        
        if not timeline or current_time == 0:
            self._draw_empty_state()
            return
        
        canvas_width = max(self.canvas.winfo_width(), 800)
        canvas_height = max(self.canvas.winfo_height(), 100)
        
        # Merge consecutive segments
        merged = []
        for pid, start, end in timeline:
            if merged and merged[-1][0] == pid and merged[-1][2] == start:
                merged[-1] = (pid, merged[-1][1], end)
            else:
                merged.append((pid, start, end))
        
        # Calculate dimensions with zoom
        bar_height = 50
        y_start = (canvas_height - bar_height) // 2
        margin = 60
        scale = ((canvas_width - 2 * margin) / current_time) * self.zoom_level
        
        # Draw segments
        for pid, start, end in merged:
            x1 = margin + start * scale
            x2 = margin + end * scale
            
            color = self.theme.get_process_color(pid)
            
            # Draw rectangle with gradient effect
            rect_id = self.canvas.create_rectangle(
                x1, y_start, x2, y_start + bar_height,
                fill=color, outline=self.theme.colors['border'],
                width=2, tags=('segment', f'p{pid}', f'{start}-{end}')
            )
            
            # Add process label
            if x2 - x1 > 30:  # Only show label if segment is wide enough
                self.canvas.create_text(
                    (x1 + x2) / 2, y_start + bar_height / 2,
                    text=f"P{pid}", font=('Segoe UI', 10, 'bold'),
                    fill='white', tags=('label',)
                )
        
        # Draw time axis
        self._draw_time_axis(current_time, margin, scale, y_start + bar_height + 20)
    
    def _draw_time_axis(self, total_time, margin, scale, axis_y):
        """Draw the time axis with markers."""
        canvas_width = max(self.canvas.winfo_width(), 800)
        
        # Main axis line
        self.canvas.create_line(
            margin, axis_y, canvas_width - margin, axis_y,
            arrow=tk.LAST, width=2, fill=self.theme.colors['fg']
        )
        
        # Time markers
        step = max(1, total_time // 15)
        for t in range(0, total_time + 1, step):
            x = margin + t * scale
            if x < canvas_width - margin:
                self.canvas.create_line(
                    x, axis_y - 5, x, axis_y + 5,
                    fill=self.theme.colors['fg'], width=2
                )
                self.canvas.create_text(
                    x, axis_y + 20, text=str(t),
                    font=('Segoe UI', 9), fill=self.theme.colors['fg']
                )
    
    def _draw_empty_state(self):
        """Draw empty state message."""
        canvas_width = max(self.canvas.winfo_width(), 800)
        canvas_height = max(self.canvas.winfo_height(), 100)
        
        self.canvas.create_text(
            canvas_width / 2, canvas_height / 2,
            text="No simulation data yet",
            font=('Segoe UI', 12, 'italic'),
            fill=self.theme.colors['text_secondary']
        )
    
    def _on_mouse_move(self, event):
        """Show tooltip on mouse hover."""
        items = self.canvas.find_overlapping(event.x, event.y, event.x, event.y)
        
        for item in items:
            tags = self.canvas.gettags(item)
            if 'segment' in tags:
                # Extract PID and time range from tags
                for tag in tags:
                    if tag.startswith('p'):
                        pid = tag[1:]
                    elif '-' in tag and tag[0].isdigit():
                        start, end = tag.split('-')
                        duration = int(end) - int(start)
                        
                        tooltip_text = f"Process P{pid}\nTime: {start} - {end}\nDuration: {duration}"
                        self._show_canvas_tooltip(event.x, event.y, tooltip_text)
                        return
        
        self._hide_canvas_tooltip()
    
    def _show_canvas_tooltip(self, x, y, text):
        """Show tooltip on canvas."""
        self._hide_canvas_tooltip()
        
        c = self.theme.colors
        self.tooltip_id = self.canvas.create_window(
            x, y - 30,
            window=tk.Label(
                self.canvas,
                text=text,
                background=c['tertiary_bg'],
                foreground=c['fg'],
                relief='solid',
                borderwidth=1,
                font=('Segoe UI', 9),
                padx=8,
                pady=4
            ),
            anchor='s'
        )
    
    def _hide_canvas_tooltip(self, event=None):
        """Hide canvas tooltip."""
        if self.tooltip_id:
            self.canvas.delete(self.tooltip_id)
            self.tooltip_id = None
    
    def _on_mousewheel(self, event):
        """Handle zoom with mousewheel."""
        if event.delta > 0:
            self.zoom_level *= 1.1
        else:
            self.zoom_level *= 0.9
        
        self.zoom_level = max(0.5, min(3.0, self.zoom_level))
        
        # Redraw with new zoom
        if self.timeline_data:
            # Find current_time from timeline
            max_time = max(end for _, _, end in self.timeline_data) if self.timeline_data else 0
            self.draw(self.timeline_data, max_time)


class CPUSchedulerModernApp:
    """Modern GUI application for CPU scheduling simulator."""
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("CPU Scheduling Simulator")
        self.root.geometry("1400x900")
        
        # Initialize theme
        self.theme = ModernTheme(self.root, theme='dark')
        
        # Data
        self.processes = []
        self.next_pid = 1
        self.scheduler = None
        self.is_running = False
        self.comparison_engine = ComparisonEngine()
        self.data_manager = DataManager()
        
        # Animation
        self.animation_speed = 500  # ms
        self.animation_id = None
        
        # Create GUI
        self._create_menu()
        self._create_gui()
        
        # Bind resize event for canvas updates
        self.root.bind('<Configure>', self._on_resize)
    
    def _create_menu(self):
        """Create application menu bar."""
        menubar = tk.Menu(self.root, bg=self.theme.colors['bg'], fg=self.theme.colors['fg'])
        self.root.config(menu=menubar)
        
        # File menu
        file_menu = tk.Menu(menubar, tearoff=0, bg=self.theme.colors['secondary_bg'], 
                           fg=self.theme.colors['fg'])
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Import Processes (JSON)", command=self._import_processes)
        file_menu.add_command(label="Export Processes (JSON)", command=self._export_processes)
        file_menu.add_separator()
        file_menu.add_command(label="Export Results (CSV)", command=self._export_results)
        file_menu.add_command(label="Export Timeline (JSON)", command=self._export_timeline)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit)
        
        # View menu
        view_menu = tk.Menu(menubar, tearoff=0, bg=self.theme.colors['secondary_bg'],
                           fg=self.theme.colors['fg'])
        menubar.add_cascade(label="View", menu=view_menu)
        view_menu.add_command(label="Toggle Theme", command=self._toggle_theme)
        view_menu.add_command(label="Comparison View", command=self._show_comparison)
        
        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0, bg=self.theme.colors['secondary_bg'],
                           fg=self.theme.colors['fg'])
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="About", command=self._show_about)
    
    def _create_gui(self):
        """Create the main GUI layout."""
        # Main container with padding
        main_container = ttk.Frame(self.root)
        main_container.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        # Top section: Controls
        self._create_control_panel(main_container)
        
        # Middle section: Process management and queue visualization
        middle_frame = ttk.Frame(main_container)
        middle_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # Left: Process table
        self._create_process_table(middle_frame)
        
        # Right: Queue and status
        self._create_queue_panel(middle_frame)
        
        # Bottom section: Timeline and statistics
        self._create_visualization_panel(main_container)
    
    def _create_control_panel(self, parent):
        """Create the control panel."""
        control_card = self.theme.create_card(parent, "Simulation Controls")
        control_card.pack(fill=tk.X, pady=(0, 10))
        
        content = ttk.Frame(control_card)
        content.pack(fill=tk.X, padx=15, pady=10)
        
        # Row 1: Algorithm and settings
        row1 = ttk.Frame(content)
        row1.pack(fill=tk.X, pady=5)
        
        ttk.Label(row1, text="Algorithm:", style='TLabel').pack(side=tk.LEFT, padx=(0, 10))
        self.algo_var = tk.StringVar(value="FCFS")
        algo_menu = ttk.Combobox(
            row1, textvariable=self.algo_var,
            values=["FCFS", "SJF", "SRTF", "Round Robin", "Priority", "MLFQ"],
            state="readonly", width=18, font=('Segoe UI', 10)
        )
        algo_menu.pack(side=tk.LEFT, padx=5)
        algo_menu.bind("<<ComboboxSelected>>", self._on_algo_change)
        ToolTip(algo_menu, "Select scheduling algorithm", self.theme)
        
        ttk.Label(row1, text="Time Quantum:", style='TLabel').pack(side=tk.LEFT, padx=(20, 10))
        self.quantum_var = tk.StringVar(value="2")
        quantum_entry = ttk.Entry(row1, textvariable=self.quantum_var, width=8,
                                  font=('Segoe UI', 10))
        quantum_entry.pack(side=tk.LEFT, padx=5)
        ToolTip(quantum_entry, "Time slice for RR/MLFQ", self.theme)
        
        ttk.Label(row1, text="Speed (ms):", style='TLabel').pack(side=tk.LEFT, padx=(20, 10))
        self.speed_var = tk.StringVar(value="500")
        speed_entry = ttk.Entry(row1, textvariable=self.speed_var, width=8,
                               font=('Segoe UI', 10))
        speed_entry.pack(side=tk.LEFT, padx=5)
        ToolTip(speed_entry, "Animation speed in milliseconds", self.theme)
        
        # Row 2: Process input
        row2 = ttk.Frame(content)
        row2.pack(fill=tk.X, pady=5)
        
        ttk.Label(row2, text="Add Process:", style='Heading.TLabel').pack(side=tk.LEFT, padx=(0, 20))
        
        ttk.Label(row2, text="Burst:", style='TLabel').pack(side=tk.LEFT, padx=5)
        self.burst_var = tk.StringVar()
        ttk.Entry(row2, textvariable=self.burst_var, width=8, 
                 font=('Segoe UI', 10)).pack(side=tk.LEFT, padx=5)
        
        ttk.Label(row2, text="Arrival:", style='TLabel').pack(side=tk.LEFT, padx=5)
        self.arrival_var = tk.StringVar(value="0")
        ttk.Entry(row2, textvariable=self.arrival_var, width=8,
                 font=('Segoe UI', 10)).pack(side=tk.LEFT, padx=5)
        
        ttk.Label(row2, text="Priority:", style='TLabel').pack(side=tk.LEFT, padx=5)
        self.priority_var = tk.StringVar(value="1")
        ttk.Entry(row2, textvariable=self.priority_var, width=8,
                 font=('Segoe UI', 10)).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(row2, text="➕ Add", command=self._add_process,
                  style='Accent.TButton').pack(side=tk.LEFT, padx=10)
        
        # Sample sets dropdown
        ttk.Label(row2, text="Sample:", style='TLabel').pack(side=tk.LEFT, padx=(20, 5))
        self.sample_var = tk.StringVar()
        sample_menu = ttk.Combobox(
            row2, textvariable=self.sample_var,
            values=list(generate_sample_sets().keys()),
            state="readonly", width=18, font=('Segoe UI', 10)
        )
        sample_menu.pack(side=tk.LEFT, padx=5)
        ttk.Button(row2, text="Load", command=self._load_sample,
                  style='Secondary.TButton').pack(side=tk.LEFT, padx=5)
        
        # Row 3: Action buttons
        row3 = ttk.Frame(content)
        row3.pack(fill=tk.X, pady=10)
        
        button_frame = ttk.Frame(row3)
        button_frame.pack(side=tk.LEFT)
        
        ttk.Button(button_frame, text="▶ Run Full", command=self._run_full,
                  style='Accent.TButton', width=15).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="⏯ Animate", command=self._animate_simulation,
                  style='Accent.TButton', width=15).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="⏭ Step", command=self._step_simulation,
                  style='Secondary.TButton', width=15).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="⏹ Reset", command=self._reset,
                  style='Secondary.TButton', width=15).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="📊 Compare All", command=self._compare_algorithms,
                  style='Secondary.TButton', width=15).pack(side=tk.LEFT, padx=5)
    
    def _create_process_table(self, parent):
        """Create the process table view."""
        table_card = self.theme.create_card(parent, "Process Table")
        table_card.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        # Toolbar
        toolbar = ttk.Frame(table_card)
        toolbar.pack(fill=tk.X, padx=15, pady=(0, 10))
        
        ttk.Button(toolbar, text="🗑 Clear All", command=self._clear_all_processes,
                  style='Secondary.TButton').pack(side=tk.LEFT, padx=5)
        ttk.Button(toolbar, text="📋 Delete Selected", command=self._delete_selected,
                  style='Secondary.TButton').pack(side=tk.LEFT, padx=5)
        
        # Table
        table_frame = ttk.Frame(table_card)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0, 15))
        
        columns = ("PID", "Arrival", "Burst", "Priority", "Remaining", "Queue", 
                  "Completion", "Waiting", "Turnaround")
        self.process_tree = ttk.Treeview(table_frame, columns=columns, show="headings",
                                         height=12)
        
        # Column headings with sorting
        column_widths = {"PID": 60, "Arrival": 70, "Burst": 70, "Priority": 70,
                        "Remaining": 90, "Queue": 60, "Completion": 100,
                        "Waiting": 70, "Turnaround": 100}
        
        for col in columns:
            self.process_tree.heading(col, text=col, 
                                     command=lambda c=col: self._sort_column(c))
            self.process_tree.column(col, width=column_widths.get(col, 80))
        
        # Scrollbars
        vsb = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.process_tree.yview)
        hsb = ttk.Scrollbar(table_frame, orient=tk.HORIZONTAL, command=self.process_tree.xview)
        self.process_tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        
        self.process_tree.grid(row=0, column=0, sticky='nsew')
        vsb.grid(row=0, column=1, sticky='ns')
        hsb.grid(row=1, column=0, sticky='ew')
        
        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)
    
    def _create_queue_panel(self, parent):
        """Create queue visualization and status panel."""
        right_frame = ttk.Frame(parent)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, padx=(10, 0))
        right_frame.config(width=320)
        
        # Status card
        status_card = self.theme.create_card(right_frame, "Status")
        status_card.pack(fill=tk.X, pady=(0, 10))
        
        status_content = ttk.Frame(status_card)
        status_content.pack(fill=tk.X, padx=15, pady=10)
        
        # Current time
        time_frame = ttk.Frame(status_content)
        time_frame.pack(fill=tk.X, pady=5)
        ttk.Label(time_frame, text="Current Time:", style='TLabel').pack(side=tk.LEFT)
        self.time_label = ttk.Label(time_frame, text="0", style='Stat.TLabel')
        self.time_label.pack(side=tk.RIGHT)
        
        # Running process
        running_frame = ttk.Frame(status_content)
        running_frame.pack(fill=tk.X, pady=5)
        ttk.Label(running_frame, text="Running:", style='TLabel').pack(side=tk.LEFT)
        self.running_label = ttk.Label(running_frame, text="CPU Idle", style='Stat.TLabel')
        self.running_label.pack(side=tk.RIGHT)
        
        # Progress bar
        ttk.Label(status_content, text="Progress:", style='TLabel').pack(anchor='w', pady=(10, 5))
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(status_content, variable=self.progress_var,
                                           maximum=100, style='TProgressbar')
        self.progress_bar.pack(fill=tk.X, pady=5)
        
        # Queue card
        queue_card = self.theme.create_card(right_frame, "Ready Queues")
        queue_card.pack(fill=tk.BOTH, expand=True)
        
        self.queue_container = ttk.Frame(queue_card)
        self.queue_container.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)
        
        self._create_queue_display()
    
    def _create_queue_display(self):
        """Create queue display based on algorithm."""
        for widget in self.queue_container.winfo_children():
            widget.destroy()
        
        algo = self.algo_var.get()
        
        if algo == "MLFQ":
            # Three queues for MLFQ
            queues_info = [
                ("Q1 - Highest Priority", "RR with small quantum"),
                ("Q2 - Medium Priority", "RR with larger quantum"),
                ("Q3 - Lowest Priority", "FCFS")
            ]
            
            self.queue_texts = []
            for title, desc in queues_info:
                frame = ttk.Frame(self.queue_container)
                frame.pack(fill=tk.X, pady=5)
                
                ttk.Label(frame, text=title, style='Heading.TLabel').pack(anchor='w')
                ttk.Label(frame, text=desc, style='Secondary.TLabel').pack(anchor='w')
                
                text = tk.Text(frame, height=3, width=35, font=('Segoe UI', 9),
                              bg=self.theme.colors['canvas_bg'], 
                              fg=self.theme.colors['fg'],
                              relief='flat', state='disabled')
                text.pack(fill=tk.X, pady=5)
                self.queue_texts.append(text)
        else:
            # Single queue
            ttk.Label(self.queue_container, text="Ready Queue",
                     style='Heading.TLabel').pack(anchor='w', pady=5)
            
            self.queue_texts = [tk.Text(self.queue_container, height=12, width=35,
                                        font=('Segoe UI', 9),
                                        bg=self.theme.colors['canvas_bg'],
                                        fg=self.theme.colors['fg'],
                                        relief='flat', state='disabled')]
            self.queue_texts[0].pack(fill=tk.BOTH, expand=True, pady=5)
    
    def _create_visualization_panel(self, parent):
        """Create timeline and statistics panel."""
        viz_card = self.theme.create_card(parent, "Execution Timeline")
        viz_card.pack(fill=tk.BOTH, expand=True)
        
        # Canvas for Gantt chart
        canvas_frame = ttk.Frame(viz_card)
        canvas_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)
        
        self.canvas = tk.Canvas(canvas_frame, height=150, 
                               bg=self.theme.colors['canvas_bg'],
                               highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
        self.gantt_chart = ModernGanttChart(self.canvas, self.theme)
        
        # Statistics
        stats_frame = ttk.Frame(viz_card)
        stats_frame.pack(fill=tk.X, padx=15, pady=(0, 15))
        
        ttk.Label(stats_frame, text="Performance Metrics",
                 style='Heading.TLabel').pack(anchor='w', pady=(0, 10))
        
        metrics_grid = ttk.Frame(stats_frame)
        metrics_grid.pack(fill=tk.X)
        
        self.stat_labels = {}
        metrics = [
            ('avg_waiting', 'Avg Waiting Time'),
            ('avg_turnaround', 'Avg Turnaround Time'),
            ('total_time', 'Total Simulation Time'),
            ('context_switches', 'Context Switches')
        ]
        
        for idx, (key, label) in enumerate(metrics):
            frame = ttk.Frame(metrics_grid)
            frame.grid(row=0, column=idx, padx=10, sticky='w')
            
            ttk.Label(frame, text=label + ":", style='TLabel').pack(anchor='w')
            self.stat_labels[key] = ttk.Label(frame, text="--", style='Stat.TLabel')
            self.stat_labels[key].pack(anchor='w')
    
    def _on_algo_change(self, event=None):
        """Handle algorithm change."""
        self._create_queue_display()
    
    def _add_process(self):
        """Add a new process."""
        try:
            burst = int(self.burst_var.get())
            arrival = int(self.arrival_var.get())
            priority = int(self.priority_var.get())
            
            if burst <= 0:
                messagebox.showerror("Error", "Burst time must be positive!")
                return
            if arrival < 0:
                messagebox.showerror("Error", "Arrival time cannot be negative!")
                return
            if priority < 1:
                messagebox.showerror("Error", "Priority must be at least 1!")
                return
            
            process = Process(self.next_pid, burst, arrival, priority)
            self.processes.append(process)
            self.next_pid += 1
            
            self._update_process_table()
            
            # Clear inputs
            self.burst_var.set("")
            self.arrival_var.set("0")
            self.priority_var.set("1")
            
        except ValueError:
            messagebox.showerror("Error", "Please enter valid numbers!")
    
    def _load_sample(self):
        """Load sample process set."""
        sample_name = self.sample_var.get()
        if not sample_name:
            messagebox.showwarning("Warning", "Please select a sample set!")
            return
        
        samples = generate_sample_sets()
        sample_data = samples.get(sample_name, [])
        
        self.processes = []
        max_pid = 0
        
        for data in sample_data:
            process = Process(data['pid'], data['burst_time'], 
                            data['arrival_time'], data['priority'])
            self.processes.append(process)
            max_pid = max(max_pid, data['pid'])
        
        self.next_pid = max_pid + 1
        self._update_process_table()
        
        messagebox.showinfo("Success", f"Loaded {len(sample_data)} processes from '{sample_name}'")
    
    def _clear_all_processes(self):
        """Clear all processes."""
        if not self.processes:
            return
        
        if messagebox.askyesno("Confirm", "Clear all processes?"):
            self.processes = []
            self.next_pid = 1
            self._update_process_table()
    
    def _delete_selected(self):
        """Delete selected process from table."""
        selection = self.process_tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a process to delete!")
            return
        
        for item in selection:
            values = self.process_tree.item(item)['values']
            pid_str = values[0]
            pid = int(pid_str.replace('P', ''))
            
            self.processes = [p for p in self.processes if p.pid != pid]
        
        self._update_process_table()
    
    def _sort_column(self, col):
        """Sort table by column."""
        # This is a placeholder - you can implement sorting logic
        pass
    
    def _reset(self):
        """Reset simulation."""
        if self.animation_id:
            self.root.after_cancel(self.animation_id)
            self.animation_id = None
        
        self.scheduler = None
        self.is_running = False
        
        self._update_process_table()
        self._update_queue_display([])
        self.gantt_chart.draw([], 0)
        self._update_statistics({})
        self.time_label.config(text="0")
        self.running_label.config(text="CPU Idle")
        self.progress_var.set(0)
    
    def _run_full(self):
        """Run full simulation."""
        if not self._validate_and_init_scheduler():
            return
        
        # Run simulation
        self.scheduler.run_full()
        
        # Update displays
        self._update_after_simulation()
        messagebox.showinfo("Complete", "Simulation finished!")
    
    def _animate_simulation(self):
        """Animate simulation step by step."""
        if not self._validate_and_init_scheduler():
            return
        
        try:
            self.animation_speed = int(self.speed_var.get())
        except:
            self.animation_speed = 500
        
        self._animate_step()
    
    def _animate_step(self):
        """Perform one animation step."""
        if not self.scheduler:
            return
        
        algo = self.algo_var.get()
        
        # Step simulation
        if algo == "MLFQ":
            running, queues, is_complete = self.scheduler.step()
            self._update_queue_display(queues)
        else:
            running, queue, is_complete = self.scheduler.step()
            self._update_queue_display(queue)
        
        # Update displays
        self._update_process_table()
        
        if self.scheduler.timeline:
            max_time = max(end for _, _, end in self.scheduler.timeline)
            self.gantt_chart.draw(self.scheduler.timeline, max_time)
        
        self.time_label.config(text=str(self.scheduler.current_time))
        
        if running:
            self.running_label.config(text=f"P{running.pid}")
        else:
            self.running_label.config(text="CPU Idle")
        
        # Update progress
        if self.scheduler.processes:
            total_burst = sum(p.burst_time for p in self.scheduler.processes)
            completed = total_burst - sum(p.remaining_time for p in self.scheduler.processes)
            progress = (completed / total_burst) * 100 if total_burst > 0 else 0
            self.progress_var.set(progress)
        
        # Continue or finish
        if not is_complete:
            self.animation_id = self.root.after(self.animation_speed, self._animate_step)
        else:
            self.scheduler.calculate_metrics()
            self._update_statistics(self.scheduler.get_statistics())
            self.running_label.config(text="Complete")
            messagebox.showinfo("Complete", "Simulation finished!")
    
    def _step_simulation(self):
        """Step simulation manually."""
        if not self._validate_and_init_scheduler():
            return
        
        algo = self.algo_var.get()
        
        if algo == "MLFQ":
            running, queues, is_complete = self.scheduler.step()
            self._update_queue_display(queues)
        else:
            running, queue, is_complete = self.scheduler.step()
            self._update_queue_display(queue)
        
        self._update_process_table()
        
        if self.scheduler.timeline:
            max_time = max(end for _, _, end in self.scheduler.timeline)
            self.gantt_chart.draw(self.scheduler.timeline, max_time)
        
        self.time_label.config(text=str(self.scheduler.current_time))
        
        if running:
            self.running_label.config(text=f"P{running.pid}")
        else:
            self.running_label.config(text="CPU Idle")
        
        if is_complete:
            self.scheduler.calculate_metrics()
            self._update_statistics(self.scheduler.get_statistics())
            self.running_label.config(text="Complete")
            messagebox.showinfo("Complete", "All processes finished!")
    
    def _validate_and_init_scheduler(self):
        """Validate inputs and initialize scheduler."""
        if not self.processes:
            messagebox.showerror("Error", "Please add processes first!")
            return False
        
        algo = self.algo_var.get()
        
        # Initialize scheduler if needed
        if not self.scheduler:
            try:
                quantum = 2
                if algo in ["Round Robin", "MLFQ"]:
                    quantum = int(self.quantum_var.get())
                    if quantum <= 0:
                        messagebox.showerror("Error", "Time quantum must be positive!")
                        return False
                
                if algo == "FCFS":
                    self.scheduler = FCFSScheduler(self.processes)
                elif algo == "SJF":
                    self.scheduler = SJFScheduler(self.processes)
                elif algo == "SRTF":
                    self.scheduler = SRTFScheduler(self.processes)
                elif algo == "Round Robin":
                    self.scheduler = RRScheduler(self.processes, quantum)
                elif algo == "Priority":
                    self.scheduler = PriorityScheduler(self.processes)
                else:  # MLFQ
                    self.scheduler = MLFQScheduler(self.processes, quantum, quantum * 2)
                
                self.is_running = True
            except ValueError:
                messagebox.showerror("Error", "Please enter valid settings!")
                return False
        
        return True
    
    def _update_after_simulation(self):
        """Update all displays after simulation completes."""
        self._update_process_table()
        
        if self.scheduler.timeline:
            self.gantt_chart.draw(self.scheduler.timeline, self.scheduler.current_time)
        
        self._update_statistics(self.scheduler.get_statistics())
        self.time_label.config(text=str(self.scheduler.current_time))
        self.running_label.config(text="Complete")
        self.progress_var.set(100)
        
        # Update queues (empty at end)
        algo = self.algo_var.get()
        if algo == "MLFQ":
            self._update_queue_display([[], [], []])
        else:
            self._update_queue_display([])
    
    def _update_process_table(self):
        """Update process table display."""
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
                p.priority,
                p.remaining_time,
                queue_info,
                p.completion_time if p.completion_time > 0 else "-",
                p.waiting_time if p.completion_time > 0 else "-",
                p.turnaround_time if p.completion_time > 0 else "-"
            ))
    
    def _update_queue_display(self, queues):
        """Update ready queue display."""
        algo = self.algo_var.get()
        
        if algo == "MLFQ" and len(queues) == 3:
            for i, queue in enumerate(queues):
                if i < len(self.queue_texts):
                    text = ", ".join([str(p) for p in queue]) if queue else "Empty"
                    self._update_text_widget(self.queue_texts[i], text)
        else:
            if self.queue_texts:
                text = ", ".join([str(p) for p in queues]) if queues else "Empty"
                self._update_text_widget(self.queue_texts[0], text)
    
    def _update_text_widget(self, widget, text):
        """Update text widget content."""
        widget.config(state='normal')
        widget.delete(1.0, tk.END)
        widget.insert(1.0, text)
        widget.config(state='disabled')
    
    def _update_statistics(self, stats):
        """Update statistics display."""
        if not stats:
            for label in self.stat_labels.values():
                label.config(text="--")
        else:
            self.stat_labels['avg_waiting'].config(text=f"{stats['avg_waiting_time']:.2f}")
            self.stat_labels['avg_turnaround'].config(text=f"{stats['avg_turnaround_time']:.2f}")
            self.stat_labels['total_time'].config(text=str(stats['total_time']))
            self.stat_labels['context_switches'].config(text=str(stats['context_switches']))
    
    def _compare_algorithms(self):
        """Compare all algorithms with current process set."""
        if not self.processes:
            messagebox.showerror("Error", "Please add processes first!")
            return
        
        self.comparison_engine = ComparisonEngine()
        
        algorithms = [
            ("FCFS", FCFSScheduler(self.processes)),
            ("SJF", SJFScheduler(self.processes)),
            ("SRTF", SRTFScheduler(self.processes)),
            ("RR (q=2)", RRScheduler(self.processes, 2)),
            ("Priority", PriorityScheduler(self.processes)),
            ("MLFQ", MLFQScheduler(self.processes, 2, 4))
        ]
        
        for name, scheduler in algorithms:
            scheduler.run_full()
            self.comparison_engine.add_result(name, scheduler)
        
        self._show_comparison()
    
    def _show_comparison(self):
        """Show comparison window."""
        if not self.comparison_engine.results:
            messagebox.showinfo("Info", "No comparison data available. Run 'Compare All' first!")
            return
        
        comp_window = tk.Toplevel(self.root)
        comp_window.title("Algorithm Comparison")
        comp_window.geometry("800x600")
        comp_window.configure(bg=self.theme.colors['bg'])
        
        # Title
        ttk.Label(comp_window, text="Algorithm Performance Comparison",
                 style='Title.TLabel').pack(pady=20)
        
        # Table
        frame = ttk.Frame(comp_window)
        frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        columns = ["Metric"] + list(self.comparison_engine.results.keys())
        tree = ttk.Treeview(frame, columns=columns, show="headings", height=15)
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=120)
        
        # Add data
        table_data = self.comparison_engine.get_comparison_table()
        for row in table_data:
            tree.insert("", tk.END, values=row)
        
        tree.pack(fill=tk.BOTH, expand=True)
        
        # Best algorithm info
        best_wait = self.comparison_engine.get_best_algorithm('avg_waiting_time')
        best_turn = self.comparison_engine.get_best_algorithm('avg_turnaround_time')
        
        info_text = f"Best for Avg Waiting Time: {best_wait[0]} ({best_wait[1]:.2f})\n"
        info_text += f"Best for Avg Turnaround Time: {best_turn[0]} ({best_turn[1]:.2f})"
        
        ttk.Label(comp_window, text=info_text, style='Heading.TLabel').pack(pady=10)
        
        # Export button
        ttk.Button(comp_window, text="Export Comparison",
                  command=lambda: self._export_comparison(),
                  style='Accent.TButton').pack(pady=10)
    
    def _toggle_theme(self):
        """Toggle between dark and light theme."""
        new_theme = self.theme.toggle_theme()
        
        # Recreate GUI with new theme
        for widget in self.root.winfo_children():
            if not isinstance(widget, tk.Menu):
                widget.destroy()
        
        self._create_menu()
        self._create_gui()
        
        # Restore data if exists
        if self.scheduler:
            self._update_process_table()
            if self.scheduler.timeline:
                self.gantt_chart.draw(self.scheduler.timeline, self.scheduler.current_time)
            self._update_statistics(self.scheduler.get_statistics())
    
    def _import_processes(self):
        """Import processes from JSON file."""
        filename = filedialog.askopenfilename(
            title="Import Processes",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if filename:
            try:
                process_data = self.data_manager.import_processes_json(filename)
                self.processes = []
                max_pid = 0
                
                for data in process_data:
                    process = Process(data['pid'], data['burst_time'],
                                    data['arrival_time'], data.get('priority', 1))
                    self.processes.append(process)
                    max_pid = max(max_pid, data['pid'])
                
                self.next_pid = max_pid + 1
                self._update_process_table()
                messagebox.showinfo("Success", f"Imported {len(process_data)} processes!")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to import: {str(e)}")
    
    def _export_processes(self):
        """Export processes to JSON file."""
        if not self.processes:
            messagebox.showwarning("Warning", "No processes to export!")
            return
        
        filename = filedialog.asksaveasfilename(
            title="Export Processes",
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if filename:
            try:
                self.data_manager.export_processes_json(self.processes, filename)
                messagebox.showinfo("Success", "Processes exported successfully!")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to export: {str(e)}")
    
    def _export_results(self):
        """Export simulation results to CSV."""
        if not self.scheduler:
            messagebox.showwarning("Warning", "No simulation results to export!")
            return
        
        filename = filedialog.asksaveasfilename(
            title="Export Results",
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        
        if filename:
            try:
                self.data_manager.export_results_csv(
                    self.scheduler, self.algo_var.get(), filename
                )
                messagebox.showinfo("Success", "Results exported successfully!")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to export: {str(e)}")
    
    def _export_timeline(self):
        """Export timeline to JSON."""
        if not self.scheduler or not self.scheduler.timeline:
            messagebox.showwarning("Warning", "No timeline data to export!")
            return
        
        filename = filedialog.asksaveasfilename(
            title="Export Timeline",
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if filename:
            try:
                self.data_manager.export_timeline_json(
                    self.scheduler, self.algo_var.get(), filename
                )
                messagebox.showinfo("Success", "Timeline exported successfully!")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to export: {str(e)}")
    
    def _export_comparison(self):
        """Export comparison results."""
        filename = filedialog.asksaveasfilename(
            title="Export Comparison",
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if filename:
            try:
                self.comparison_engine.export_comparison(filename)
                messagebox.showinfo("Success", "Comparison exported successfully!")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to export: {str(e)}")
    
    def _show_about(self):
        """Show about dialog."""
        about_text = """CPU Scheduling Simulator
Version 2.0

A modern desktop application for simulating
and comparing CPU scheduling algorithms.

Algorithms:
• FCFS (First-Come, First-Served)
• SJF (Shortest Job First)
• SRTF (Shortest Remaining Time First)
• Round Robin
• Priority Scheduling
• MLFQ (Multi-Level Feedback Queue)

Features:
• Real-time visualization
• Algorithm comparison
• Import/Export functionality
• Dark/Light theme support
"""
        messagebox.showinfo("About", about_text)
    
    def _on_resize(self, event=None):
        """Handle window resize events."""
        # Redraw Gantt chart on resize
        if self.scheduler and self.scheduler.timeline:
            self.gantt_chart.draw(self.scheduler.timeline, self.scheduler.current_time)
    
    def run(self):
        """Start the application."""
        self.root.mainloop()


if __name__ == "__main__":
    app = CPUSchedulerModernApp()
    app.run()
