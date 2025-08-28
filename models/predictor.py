"""
Cycle prediction algorithms for CycleTracker
"""

from datetime import datetime, date, timedelta
from typing import List, Tuple, Optional
import numpy as np

class CyclePredictor:
    def __init__(self, cycle_data: List[Tuple]):
        """
        Initialize predictor with user's cycle data
        cycle_data: List of tuples (start_date, end_date) as strings
        """
        self.cycle_data = cycle_data
        self.cycle_lengths = []
        self.period_lengths = []
        self._calculate_statistics()
    
    def _calculate_statistics(self):
        """Calculate cycle and period statistics"""
        if len(self.cycle_data) < 2:
            return
        
        # Calculate cycle lengths (days between start dates)
        # Handle both string dates and tuples with IDs
        processed_cycles = []
        for cycle in self.cycle_data:
            if isinstance(cycle[1], str):  # String dates
                processed_cycles.append((cycle[1], cycle[2]))
            else:  # Assume it's a tuple with ID first
                processed_cycles.append((cycle[1], cycle[2]))  # Extract start_date, end_date
        
        sorted_cycles = sorted(processed_cycles, key=lambda x: x[0])
        for i in range(1, len(sorted_cycles)):
            prev_start = datetime.strptime(str(sorted_cycles[i-1][0]), "%Y-%m-%d").date()
            curr_start = datetime.strptime(str(sorted_cycles[i][0]), "%Y-%m-%d").date()
            self.cycle_lengths.append((curr_start - prev_start).days)
        
        # Calculate period lengths (duration of each period)
        for start_date, end_date in sorted_cycles:
            start = datetime.strptime(str(start_date), "%Y-%m-%d").date()
            end = datetime.strptime(str(end_date), "%Y-%m-%d").date()
            self.period_lengths.append((end - start).days + 1)  # +1 to include start day
    
    def predict_next_cycles(self, num_cycles: int = 12) -> List[dict]:
        """
        Predict next N cycles with ovulation and fertility windows
        Returns list of dictionaries with prediction data
        """
        if len(self.cycle_lengths) < 2:
            return []  # Need at least 2 cycles for prediction
        
        # Calculate average cycle length and period length
        avg_cycle_length = np.mean(self.cycle_lengths)
        avg_period_length = np.mean(self.period_lengths)
        cycle_std = np.std(self.cycle_lengths)
        
        predictions = []
        # Handle both string dates and tuples with IDs
        processed_cycles = []
        for cycle in self.cycle_data:
            if isinstance(cycle[1], str):  # String dates
                processed_cycles.append((cycle[1], cycle[2]))
            else:  # Assume it's a tuple with ID first
                processed_cycles.append((cycle[1], cycle[2]))  # Extract start_date, end_date
        
        last_cycle = sorted(processed_cycles, key=lambda x: x[0])[-1]
        last_start_date = datetime.strptime(str(last_cycle[0]), "%Y-%m-%d").date()
        
        for i in range(num_cycles):
            # Calculate next cycle start date
            next_start = last_start_date + timedelta(days=int(avg_cycle_length * (i + 1)))
            
            # Calculate next cycle end date
            next_end = next_start + timedelta(days=int(avg_period_length) - 1)
            
            # Calculate ovulation date (typically 14 days before next period)
            ovulation_date = next_start + timedelta(days=int(avg_cycle_length) - 14)
            
            # Calculate fertility window (5 days before ovulation to 1 day after)
            fertility_start = ovulation_date - timedelta(days=5)
            fertility_end = ovulation_date + timedelta(days=1)
            
            predictions.append({
                "period_start": next_start,
                "period_end": next_end,
                "ovulation_date": ovulation_date,
                "fertility_start": fertility_start,
                "fertility_end": fertility_end,
                "cycle_length": int(avg_cycle_length),
                "period_length": int(avg_period_length),
                "confidence": max(0, 100 - int(cycle_std * 2))  # Confidence based on cycle regularity
            })
        
        return predictions
    
    def get_health_insights(self) -> List[str]:
        """Generate health insights based on cycle data"""
        insights = []
        
        if len(self.cycle_lengths) < 3:
            insights.append("Keep tracking more cycles to get personalized health insights.")
            return insights
        
        avg_cycle = np.mean(self.cycle_lengths)
        avg_period = np.mean(self.period_lengths)
        cycle_variability = np.std(self.cycle_lengths)
        
        # Cycle length insights
        if avg_cycle < 21:
            insights.append("Your cycles are shorter than average. Consider consulting with a healthcare provider if this is unusual for you.")
        elif avg_cycle > 35:
            insights.append("Your cycles are longer than average. This could be normal for you, but consult a healthcare provider if concerned.")
        else:
            insights.append("Your cycle length is within the typical range (21-35 days).")
        
        # Period length insights
        if avg_period > 7:
            insights.append("Your periods are longer than average. Tracking symptoms might help identify patterns.")
        elif avg_period < 3:
            insights.append("Your periods are shorter than average. Tracking symptoms might help identify patterns.")
        else:
            insights.append("Your period duration is within the typical range (3-7 days).")
        
        # Regularity insights
        if cycle_variability > 5:
            insights.append("Your cycle lengths vary significantly. Tracking other factors (stress, diet, exercise) might help identify patterns.")
        else:
            insights.append("Your cycles are very regular, which is generally a sign of good reproductive health.")
        
        # General wellness tips
        insights.append("Regular exercise, balanced nutrition, and stress management can positively impact your cycle.")
        insights.append("Staying hydrated and getting adequate sleep supports hormonal balance.")
        
        return insights