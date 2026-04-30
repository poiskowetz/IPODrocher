"""
Module: domain.clock
Purpose: Independent time management and index tracking for the simulation.
Dependencies: logging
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
        """
        Initialize the clock.
        
        Args:
            total_ticks: Maximum index in the market data array.
        """
        self._current_index: int = 0
        self._total_ticks: int = total_ticks
        self._is_paused: bool = True  # Starts paused by default

    @property
    def current_index(self) -> int:
        return self._current_index

    @property
    def is_paused(self) -> bool:
        return self._is_paused

    def tick(self) -> bool:
        """
        Advances the simulation time by one index if not paused.
        
        Returns:
            bool: True if tick was successful, False otherwise.
        """
        if self._is_paused:
            return False
        
        if self._current_index < self._total_ticks - 1:
            self._current_index += 1
            return True
        
        logger.info("Clock: Reached end of market data.")
        return False

    def pause(self) -> None:
        """Stops the time progression."""
        if not self._is_paused:
            self._is_paused = True
            logger.info(f"Clock: Simulation paused at index {self._current_index}")

    def resume(self) -> None:
        """Resumes the time progression."""
        if self._is_paused:
            self._is_paused = False
            logger.info(f"Clock: Simulation resumed at index {self._current_index}")