#!/usr/bin/env python3
"""
Performance Monitoring System for Enhanced Geochemical Engine
============================================================

This module provides comprehensive performance monitoring capabilities:
- Execution time tracking for different solver components
- Memory usage monitoring
- Performance profiling and bottleneck identification
- Automatic performance reporting
"""

import time
import psutil
import os
import json
import numpy as np
from typing import Dict, Any, List, Optional, Callable
from functools import wraps
from collections import defaultdict, deque
import threading
from dataclasses import dataclass, asdict
from datetime import datetime
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class PerformanceMetrics:
    """Data class for storing performance metrics."""
    function_name: str
    execution_time: float
    memory_usage_mb: float
    cpu_percent: float
    iterations: int = 0
    convergence: bool = False
    error_count: int = 0
    timestamp: str = ""


class PerformanceMonitor:
    """Main performance monitoring class."""
    
    def __init__(self, enable_monitoring: bool = True):
        self.enable_monitoring = enable_monitoring
        self.metrics_history: List[PerformanceMetrics] = []
        self.current_session = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.session_metrics: Dict[str, List[PerformanceMetrics]] = defaultdict(list)
        self._lock = threading.Lock()
        
        # Performance thresholds
        self.slow_threshold = 1.0  # seconds
        self.memory_threshold = 500  # MB
        self.cpu_threshold = 80  # percent
        
        # Initialize process monitoring
        self.process = psutil.Process(os.getpid())
    
    def start_monitoring(self):
        """Start performance monitoring session."""
        if not self.enable_monitoring:
            return
        
        logger.info(f"Starting performance monitoring session: {self.current_session}")
        self.metrics_history.clear()
        self.session_metrics.clear()
    
    def stop_monitoring(self):
        """Stop performance monitoring and generate report."""
        if not self.enable_monitoring:
            return
        
        logger.info("Stopping performance monitoring")
        self._generate_performance_report()
    
    def monitor_function(self, function_name: str = None):
        """Decorator to monitor function performance."""
        def decorator(func: Callable) -> Callable:
            @wraps(func)
            def wrapper(*args, **kwargs):
                if not self.enable_monitoring:
                    return func(*args, **kwargs)
                
                name = function_name or func.__name__
                start_time = time.time()
                start_memory = self.process.memory_info().rss / 1024 / 1024  # MB
                start_cpu = self.process.cpu_percent()
                
                try:
                    result = func(*args, **kwargs)
                    success = True
                    error_count = 0
                except Exception as e:
                    success = False
                    error_count = 1
                    raise e
                finally:
                    end_time = time.time()
                    end_memory = self.process.memory_info().rss / 1024 / 1024  # MB
                    end_cpu = self.process.cpu_percent()
                    
                    execution_time = end_time - start_time
                    memory_usage = end_memory - start_memory
                    cpu_usage = (start_cpu + end_cpu) / 2
                    
                    metrics = PerformanceMetrics(
                        function_name=name,
                        execution_time=execution_time,
                        memory_usage_mb=memory_usage,
                        cpu_percent=cpu_usage,
                        convergence=success,
                        error_count=error_count,
                        timestamp=datetime.now().isoformat()
                    )
                    
                    with self._lock:
                        self.metrics_history.append(metrics)
                        self.session_metrics[name].append(metrics)
                    
                    # Log slow functions
                    if execution_time > self.slow_threshold:
                        logger.warning(f"Slow function detected: {name} took {execution_time:.3f}s")
                    
                    if memory_usage > self.memory_threshold:
                        logger.warning(f"High memory usage: {name} used {memory_usage:.1f}MB")
                
                return result
            return wrapper
        return decorator
    
    def monitor_solver_iteration(self, solver_name: str, iteration: int, residual_norm: float, 
                                convergence: bool = False):
        """Monitor individual solver iterations."""
        if not self.enable_monitoring:
            return
        
        metrics = PerformanceMetrics(
            function_name=f"{solver_name}_iteration_{iteration}",
            execution_time=0.0,  # Will be calculated by the calling function
            memory_usage_mb=self.process.memory_info().rss / 1024 / 1024,
            cpu_percent=self.process.cpu_percent(),
            iterations=iteration,
            convergence=convergence,
            timestamp=datetime.now().isoformat()
        )
        
        with self._lock:
            self.metrics_history.append(metrics)
    
    def get_performance_summary(self) -> Dict[str, Any]:
        """Get a summary of performance metrics."""
        if not self.metrics_history:
            return {"message": "No performance data available"}
        
        summary = {
            "total_functions_called": len(self.metrics_history),
            "total_execution_time": sum(m.execution_time for m in self.metrics_history),
            "average_execution_time": np.mean([m.execution_time for m in self.metrics_history]),
            "max_execution_time": max(m.execution_time for m in self.metrics_history),
            "total_memory_usage": sum(m.memory_usage_mb for m in self.metrics_history),
            "average_memory_usage": np.mean([m.memory_usage_mb for m in self.metrics_history]),
            "max_memory_usage": max(m.memory_usage_mb for m in self.metrics_history),
            "success_rate": sum(1 for m in self.metrics_history if m.convergence) / len(self.metrics_history),
            "error_count": sum(m.error_count for m in self.metrics_history),
            "session_id": self.current_session
        }
        
        # Function-specific statistics
        function_stats = {}
        for func_name, metrics_list in self.session_metrics.items():
            if metrics_list:
                function_stats[func_name] = {
                    "call_count": len(metrics_list),
                    "total_time": sum(m.execution_time for m in metrics_list),
                    "average_time": np.mean([m.execution_time for m in metrics_list]),
                    "max_time": max(m.execution_time for m in metrics_list),
                    "success_rate": sum(1 for m in metrics_list if m.convergence) / len(metrics_list)
                }
        
        summary["function_statistics"] = function_stats
        return summary
    
    def _generate_performance_report(self):
        """Generate and save a detailed performance report."""
        if not self.metrics_history:
            return
        
        summary = self.get_performance_summary()
        
        # Save detailed report
        report_filename = f"performance_report_{self.current_session}.json"
        with open(report_filename, 'w') as f:
            json.dump({
                "summary": summary,
                "detailed_metrics": [asdict(m) for m in self.metrics_history]
            }, f, indent=2)
        
        logger.info(f"Performance report saved to: {report_filename}")
        
        # Print summary to console
        print("\n" + "="*60)
        print("PERFORMANCE SUMMARY")
        print("="*60)
        print(f"Session ID: {summary['session_id']}")
        print(f"Total functions called: {summary['total_functions_called']}")
        print(f"Total execution time: {summary['total_execution_time']:.3f}s")
        print(f"Average execution time: {summary['average_execution_time']:.3f}s")
        print(f"Max execution time: {summary['max_execution_time']:.3f}s")
        print(f"Success rate: {summary['success_rate']:.1%}")
        print(f"Total errors: {summary['error_count']}")
        print("="*60)
        
        # Show slowest functions
        if summary['function_statistics']:
            print("\nSLOWEST FUNCTIONS:")
            sorted_funcs = sorted(
                summary['function_statistics'].items(),
                key=lambda x: x[1]['total_time'],
                reverse=True
            )[:5]
            
            for func_name, stats in sorted_funcs:
                print(f"  {func_name}: {stats['total_time']:.3f}s ({stats['call_count']} calls)")
        
        print("="*60 + "\n")


# Global performance monitor instance
performance_monitor = PerformanceMonitor(enable_monitoring=True)


def performance_timer(func_name: str = None):
    """Simple decorator for timing function execution."""
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            start_time = time.time()
            result = func(*args, **kwargs)
            end_time = time.time()
            
            name = func_name or func.__name__
            execution_time = end_time - start_time
            
            # Log to performance monitor
            if performance_monitor.enable_monitoring:
                metrics = PerformanceMetrics(
                    function_name=name,
                    execution_time=execution_time,
                    memory_usage_mb=0.0,
                    cpu_percent=0.0,
                    convergence=True,
                    timestamp=datetime.now().isoformat()
                )
                performance_monitor.metrics_history.append(metrics)
            
            return result
        return wrapper
    return decorator


class SolverProfiler:
    """Specialized profiler for solver performance analysis."""
    
    def __init__(self):
        self.iteration_times = []
        self.residual_history = []
        self.memory_history = []
        self.start_time = None
        self.end_time = None
    
    def start_profiling(self):
        """Start profiling a solver run."""
        self.start_time = time.time()
        self.iteration_times.clear()
        self.residual_history.clear()
        self.memory_history.clear()
    
    def record_iteration(self, iteration: int, residual_norm: float, 
                        convergence: bool = False):
        """Record metrics for a solver iteration."""
        current_time = time.time()
        if self.start_time:
            iteration_time = current_time - self.start_time
            self.iteration_times.append(iteration_time)
        
        self.residual_history.append(residual_norm)
        
        # Record memory usage
        process = psutil.Process(os.getpid())
        memory_mb = process.memory_info().rss / 1024 / 1024
        self.memory_history.append(memory_mb)
    
    def stop_profiling(self):
        """Stop profiling and return results."""
        self.end_time = time.time()
        
        if not self.iteration_times:
            return {}
        
        total_time = self.end_time - self.start_time
        avg_iteration_time = np.mean(self.iteration_times) if self.iteration_times else 0
        
        return {
            "total_time": total_time,
            "iterations": len(self.iteration_times),
            "average_iteration_time": avg_iteration_time,
            "max_iteration_time": max(self.iteration_times) if self.iteration_times else 0,
            "convergence_rate": len([r for r in self.residual_history if r < 1e-6]) / len(self.residual_history),
            "final_residual": self.residual_history[-1] if self.residual_history else float('inf'),
            "memory_usage": {
                "average": np.mean(self.memory_history) if self.memory_history else 0,
                "max": max(self.memory_history) if self.memory_history else 0,
                "final": self.memory_history[-1] if self.memory_history else 0
            }
        }


# Convenience functions for quick performance monitoring
def quick_timer(func):
    """Quick timing decorator for simple performance measurement."""
    @wraps(func)
    def wrapper(*args, **kwargs):
        start = time.time()
        result = func(*args, **kwargs)
        end = time.time()
        print(f"{func.__name__} took {end - start:.4f} seconds")
        return result
    return wrapper


def memory_monitor(func):
    """Decorator to monitor memory usage of a function."""
    @wraps(func)
    def wrapper(*args, **kwargs):
        process = psutil.Process(os.getpid())
        start_memory = process.memory_info().rss / 1024 / 1024  # MB
        
        result = func(*args, **kwargs)
        
        end_memory = process.memory_info().rss / 1024 / 1024  # MB
        memory_diff = end_memory - start_memory
        
        print(f"{func.__name__} memory usage: {memory_diff:.2f} MB")
        return result
    return wrapper 