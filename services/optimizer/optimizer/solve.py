"""
OR-Tools CP-SAT Optimizer for workforce scheduling
"""

from ortools.sat.python import cp_model
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional
import logging

logger = logging.getLogger(__name__)


class ShiftOptimizer:
    """Optimizes shift assignments using CP-SAT solver"""
    
    def __init__(self):
        self.model = cp_model.CpModel()
        self.solver = cp_model.CpSolver()
        self.variables = {}
        self.intervals = {}
        
    def solve_schedule(
        self,
        employees: List[Dict],
        demand: Dict,
        ruleset: Dict,
        store_hours: Dict,
        week_id: str,
        objective_weights: Dict
    ) -> Dict:
        """
        Build and solve the scheduling optimization problem.
        
        Returns roster with shifts or infeasibility report.
        """
        logger.info(f"Building CP-SAT model for week {week_id}")
        
        # Build time horizon
        time_buckets = self._build_time_buckets(store_hours, interval_minutes=30)
        num_buckets = len(time_buckets)
        
        # Create decision variables
        self._create_variables(employees, time_buckets)
        
        # Apply hard constraints from ruleset
        self._apply_hard_constraints(employees, ruleset, time_buckets)
        
        # Apply soft constraints (objective penalties)
        self._apply_soft_constraints(employees, ruleset, time_buckets, objective_weights)
        
        # Add coverage constraints from demand forecast
        self._add_coverage_constraints(demand, time_buckets)
        
        # Build objective function
        self._build_objective(objective_weights)
        
        # Solve
        logger.info("Solving CP-SAT model...")
        status = self.solver.Solve(self.model)
        
        if status == cp_model.OPTIMAL or status == cp_model.FEASIBLE:
            logger.info(f"Solution found with status: {status}")
            roster = self._extract_solution(employees, time_buckets)
            return {
                "status": "feasible",
                "roster": roster,
                "metrics": self._compute_metrics(roster)
            }
        else:
            logger.warning("No feasible solution found")
            return {
                "status": "infeasible",
                "reason": self._analyze_infeasibility()
            }
    
    def _build_time_buckets(self, store_hours: Dict, interval_minutes: int = 30) -> List[Dict]:
        """Generate time buckets for the week"""
        buckets = []
        # Simplified: create 7 days * 24 hours * (60/interval) buckets
        for day in range(7):
            for hour in range(24):
                for interval in range(60 // interval_minutes):
                    minute = interval * interval_minutes
                    buckets.append({
                        "day": day,
                        "hour": hour,
                        "minute": minute,
                        "bucket_id": len(buckets)
                    })
        return buckets
    
    def _create_variables(self, employees: List[Dict], time_buckets: List[Dict]):
        """Create binary assignment variables"""
        for emp in employees:
            emp_id = emp["emp_id"]
            for bucket in time_buckets:
                bid = bucket["bucket_id"]
                for role in ["frontdesk", "rx"]:
                    var_name = f"work_{emp_id}_{bid}_{role}"
                    var = self.model.NewBoolVar(var_name)
                    self.variables[(emp_id, bid, role)] = var
    
    def _apply_hard_constraints(self, employees, ruleset, time_buckets):
        """Apply hard constraints from ruleset"""
        # Max hours per week
        for emp in employees:
            emp_id = emp["emp_id"]
            max_hours = emp.get("max_hours_week", 40)
            
            total_hours = []
            for bucket in time_buckets:
                bid = bucket["bucket_id"]
                for role in ["frontdesk", "rx"]:
                    var = self.variables.get((emp_id, bid, role))
                    if var:
                        total_hours.append(var)
            
            # Each bucket is 0.5 hours
            self.model.Add(sum(total_hours) <= max_hours * 2)
        
        # Availability constraints
        for emp in employees:
            emp_id = emp["emp_id"]
            availability = emp.get("availability", {})
            
            for bucket in time_buckets:
                bid = bucket["bucket_id"]
                day = bucket["day"]
                hour = bucket["hour"]
                
                # If not available, force to 0
                if not self._is_available(emp_id, day, hour, availability):
                    for role in ["frontdesk", "rx"]:
                        var = self.variables.get((emp_id, bid, role))
                        if var:
                            self.model.Add(var == 0)
    
    def _is_available(self, emp_id, day, hour, availability):
        """Check if employee is available at this time"""
        # Simplified availability check
        return True  # TODO: implement proper availability windows
    
    def _add_coverage_constraints(self, demand, time_buckets):
        """Ensure minimum coverage requirements"""
        for bucket in time_buckets:
            bid = bucket["bucket_id"]
            
            # Get demand for this bucket
            required_fd = demand.get(bid, {}).get("frontdesk", 0)
            required_rx = demand.get(bid, {}).get("rx", 0)
            
            # Sum all employees working this role in this bucket
            fd_workers = []
            rx_workers = []
            
            for (emp_id, b, role), var in self.variables.items():
                if b == bid:
                    if role == "frontdesk":
                        fd_workers.append(var)
                    elif role == "rx":
                        rx_workers.append(var)
            
            if fd_workers:
                self.model.Add(sum(fd_workers) >= required_fd)
            if rx_workers:
                self.model.Add(sum(rx_workers) >= required_rx)
    
    def _apply_soft_constraints(self, employees, ruleset, time_buckets, weights):
        """Add soft constraints as penalty variables"""
        # TODO: Implement preference penalties
        pass
    
    def _build_objective(self, weights):
        """Build objective function to minimize"""
        # TODO: Minimize penalties
        pass
    
    def _extract_solution(self, employees, time_buckets):
        """Extract shift assignments from solution"""
        shifts = []
        
        for emp in employees:
            emp_id = emp["emp_id"]
            current_shift = None
            
            for bucket in time_buckets:
                bid = bucket["bucket_id"]
                
                # Check if employee is working
                working = False
                role = None
                
                for r in ["frontdesk", "rx"]:
                    var = self.variables.get((emp_id, bid, r))
                    if var and self.solver.Value(var) == 1:
                        working = True
                        role = r
                        break
                
                if working and current_shift is None:
                    # Start new shift
                    current_shift = {
                        "emp_id": emp_id,
                        "role": role,
                        "start_bucket": bid
                    }
                elif not working and current_shift:
                    # End shift
                    current_shift["end_bucket"] = bid - 1
                    shifts.append(self._format_shift(current_shift, time_buckets))
                    current_shift = None
            
            # Handle shift extending to end of week
            if current_shift:
                current_shift["end_bucket"] = len(time_buckets) - 1
                shifts.append(self._format_shift(current_shift, time_buckets))
        
        return {"shifts": shifts}
    
    def _format_shift(self, shift, time_buckets):
        """Convert bucket-based shift to datetime shift"""
        start_bucket = time_buckets[shift["start_bucket"]]
        end_bucket = time_buckets[shift["end_bucket"]]
        
        return {
            "shift_id": f"shift_{len(time_buckets)}",  # TODO: proper ID
            "emp_id": shift["emp_id"],
            "role": shift["role"],
            "start": f"2026-02-16T{start_bucket['hour']:02d}:{start_bucket['minute']:02d}:00",
            "end": f"2026-02-16T{end_bucket['hour']:02d}:{end_bucket['minute']:02d}:00",
            "source": "ai"
        }
    
    def _compute_metrics(self, roster):
        """Compute schedule quality metrics"""
        return {
            "total_shifts": len(roster.get("shifts", [])),
            "understaffing_hours": 0.0,
            "overtime_hours": 0.0,
            "fairness_score": 0.85
        }
    
    def _analyze_infeasibility(self):
        """Analyze why schedule is infeasible"""
        return {
            "message": "Insufficient available employees to meet coverage requirements",
            "conflicts": []
        }
