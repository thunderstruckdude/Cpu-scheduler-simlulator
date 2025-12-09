"""
Utilities for exporting, importing, and comparing simulation results.
"""

import json
import csv
from typing import List, Dict
from datetime import datetime


class DataManager:
    """Handles import/export of process data and simulation results."""
    
    @staticmethod
    def export_processes_json(processes: List, filename: str):
        """Export process list to JSON file."""
        data = {
            'export_date': datetime.now().isoformat(),
            'processes': [
                {
                    'pid': p.pid,
                    'burst_time': p.burst_time,
                    'arrival_time': p.arrival_time,
                    'priority': p.priority
                }
                for p in processes
            ]
        }
        
        with open(filename, 'w') as f:
            json.dump(data, f, indent=2)
    
    @staticmethod
    def import_processes_json(filename: str) -> List[Dict]:
        """Import process list from JSON file."""
        with open(filename, 'r') as f:
            data = json.load(f)
        
        return data.get('processes', [])
    
    @staticmethod
    def export_results_csv(scheduler, algorithm_name: str, filename: str):
        """Export simulation results to CSV file."""
        with open(filename, 'w', newline='') as f:
            writer = csv.writer(f)
            
            # Header
            writer.writerow(['CPU Scheduling Simulation Results'])
            writer.writerow(['Algorithm:', algorithm_name])
            writer.writerow(['Export Date:', datetime.now().strftime('%Y-%m-%d %H:%M:%S')])
            writer.writerow([])
            
            # Statistics
            stats = scheduler.get_statistics()
            writer.writerow(['Statistics'])
            writer.writerow(['Average Waiting Time', f"{stats['avg_waiting_time']:.2f}"])
            writer.writerow(['Average Turnaround Time', f"{stats['avg_turnaround_time']:.2f}"])
            writer.writerow(['Total Simulation Time', stats['total_time']])
            writer.writerow(['Context Switches', stats['context_switches']])
            writer.writerow([])
            
            # Process details
            writer.writerow(['Process Details'])
            writer.writerow(['PID', 'Arrival Time', 'Burst Time', 'Completion Time', 
                           'Waiting Time', 'Turnaround Time'])
            
            for p in scheduler.processes:
                writer.writerow([
                    f"P{p.pid}",
                    p.arrival_time,
                    p.burst_time,
                    p.completion_time,
                    p.waiting_time,
                    p.turnaround_time
                ])
    
    @staticmethod
    def export_timeline_json(scheduler, algorithm_name: str, filename: str):
        """Export execution timeline to JSON file."""
        data = {
            'algorithm': algorithm_name,
            'export_date': datetime.now().isoformat(),
            'total_time': scheduler.current_time,
            'timeline': [
                {
                    'pid': pid,
                    'start': start,
                    'end': end
                }
                for pid, start, end in scheduler.timeline
            ]
        }
        
        with open(filename, 'w') as f:
            json.dump(data, f, indent=2)


class ComparisonEngine:
    """Compare results from multiple scheduling algorithms."""
    
    def __init__(self):
        self.results = {}
    
    def add_result(self, algorithm_name: str, scheduler):
        """Add a simulation result for comparison."""
        stats = scheduler.get_statistics()
        
        self.results[algorithm_name] = {
            'avg_waiting_time': stats['avg_waiting_time'],
            'avg_turnaround_time': stats['avg_turnaround_time'],
            'total_time': stats['total_time'],
            'context_switches': stats['context_switches'],
            'processes': [
                {
                    'pid': p.pid,
                    'waiting_time': p.waiting_time,
                    'turnaround_time': p.turnaround_time,
                    'completion_time': p.completion_time
                }
                for p in scheduler.processes
            ]
        }
    
    def get_best_algorithm(self, metric='avg_waiting_time'):
        """Determine which algorithm performs best for a given metric."""
        if not self.results:
            return None
        
        best_algo = min(self.results.items(), key=lambda x: x[1][metric])
        return best_algo[0], best_algo[1][metric]
    
    def get_comparison_table(self):
        """Get a comparison table of all algorithms."""
        if not self.results:
            return []
        
        metrics = ['avg_waiting_time', 'avg_turnaround_time', 'total_time', 'context_switches']
        
        table = []
        for metric in metrics:
            row = [metric.replace('_', ' ').title()]
            for algo in self.results:
                value = self.results[algo][metric]
                row.append(f"{value:.2f}" if isinstance(value, float) else str(value))
            table.append(row)
        
        return table
    
    def export_comparison(self, filename: str):
        """Export comparison results to JSON."""
        data = {
            'export_date': datetime.now().isoformat(),
            'algorithms': list(self.results.keys()),
            'results': self.results,
            'best_by_metric': {
                'avg_waiting_time': self.get_best_algorithm('avg_waiting_time'),
                'avg_turnaround_time': self.get_best_algorithm('avg_turnaround_time'),
                'context_switches': self.get_best_algorithm('context_switches')
            }
        }
        
        with open(filename, 'w') as f:
            json.dump(data, f, indent=2)


def generate_sample_sets():
    """Generate various sample process sets for testing."""
    
    return {
        'Basic': [
            {'pid': 1, 'burst_time': 5, 'arrival_time': 0, 'priority': 2},
            {'pid': 2, 'burst_time': 3, 'arrival_time': 1, 'priority': 1},
            {'pid': 3, 'burst_time': 8, 'arrival_time': 2, 'priority': 3},
            {'pid': 4, 'burst_time': 6, 'arrival_time': 3, 'priority': 2},
        ],
        'Staggered Arrivals': [
            {'pid': 1, 'burst_time': 10, 'arrival_time': 0, 'priority': 3},
            {'pid': 2, 'burst_time': 4, 'arrival_time': 2, 'priority': 1},
            {'pid': 3, 'burst_time': 6, 'arrival_time': 4, 'priority': 2},
            {'pid': 4, 'burst_time': 3, 'arrival_time': 6, 'priority': 1},
            {'pid': 5, 'burst_time': 7, 'arrival_time': 8, 'priority': 2},
        ],
        'Priority Test': [
            {'pid': 1, 'burst_time': 8, 'arrival_time': 0, 'priority': 3},
            {'pid': 2, 'burst_time': 4, 'arrival_time': 0, 'priority': 1},
            {'pid': 3, 'burst_time': 9, 'arrival_time': 0, 'priority': 2},
            {'pid': 4, 'burst_time': 5, 'arrival_time': 0, 'priority': 1},
        ],
        'Long Jobs': [
            {'pid': 1, 'burst_time': 20, 'arrival_time': 0, 'priority': 2},
            {'pid': 2, 'burst_time': 15, 'arrival_time': 2, 'priority': 1},
            {'pid': 3, 'burst_time': 25, 'arrival_time': 4, 'priority': 3},
        ],
        'Many Short Jobs': [
            {'pid': i, 'burst_time': 2 + (i % 3), 'arrival_time': i // 2, 'priority': (i % 3) + 1}
            for i in range(1, 11)
        ],
    }
