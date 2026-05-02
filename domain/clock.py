"""
Module: domain.clock
Purpose: Time management with Grade Period countdown logic.
Dependencies: logging, numpy
"""

import logging

logger = logging.getLogger(__name__)

class SimulationClock:
    """
    Manages simulation time through index tracking.
    
    INVARIANTS:
    - current_index >= 0
    - current_index < total_ticks
    """
    
    def __init__(self, total_ticks: int):
        self._current_index: int = 0
        self._total_ticks: int = total_ticks
        self._is_paused: bool = True

    @property
    def current_index(self) -> int:
        return self._current_index

    @property
    def is_paused(self) -> bool:
        return self._is_paused

    def tick(self) -> bool:
        """Advance time by one step if not paused."""
        if self._is_paused:
            return False
        
        if self._current_index < self._total_ticks - 1:
            self._current_index += 1
            return True
        return False

    def pause(self) -> None:
        self._is_paused = True

    def resume(self) -> None:
        self._is_paused = False

    def get_time_remaining(self, timestamps) -> str:
        """
        Calculates time remaining until the end of the data set.
        
        Args:
            timestamps: NumPy array of datetime64[ns]
            
        Returns: 
            String formatted as 'Xd Xh Xm'
        """
        current_ts = timestamps[self._current_index]
        last_ts = timestamps[-1]
        
        # Calculate difference in minutes using numpy operations
        diff_minutes = (last_ts - current_ts).astype('timedelta64[m]').astype(int)
        
        days = diff_minutes // (24 * 60)
        hours = (diff_minutes % (24 * 60)) // 60
        minutes = diff_minutes % 60
        
        if days > 0:
            return f"{days}d {hours:02d}h {minutes:02d}m"
        return f"{hours:02d}h {minutes:02d}m"