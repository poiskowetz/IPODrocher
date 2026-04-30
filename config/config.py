"""
Module: config.config
Purpose: Centralized application configuration and constants.
Dependencies: pydantic-settings
"""

from pathlib import Path
from pydantic_settings import BaseSettings

class AppConfig(BaseSettings):
    """
    Centralized configuration settings for the IPO Drocher application.
    
    INVARIANTS:
    - Directories for data and storage are verified on initialization.
    - Deposit limits are strictly enforced in the UI.
    """
    # Base paths
    BASE_DIR: Path = Path(__file__).parent.parent
    DATA_DIR: Path = BASE_DIR / "data"
    STORAGE_DIR: Path = BASE_DIR / "storage"
    
    # Simulation parameters
    DEFAULT_DEPOSIT: float = 10000.0
    MIN_DEPOSIT: float = 100.0
    MAX_DEPOSIT: float = 100000.0
    
    DEFAULT_SPREAD_RATE: float = 0.00036
    TIME_ACCELERATION: int = 60
    
    # Persistence
    DB_FILENAME: str = "ipo_drocher.db"

    @property
    def db_path(self) -> Path:
        """Return absolute path to the SQLite database"""
        return self.STORAGE_DIR / self.DB_FILENAME

    class Config:
        env_file = ".env"
        case_sensitive = True

# Global singleton
config = AppConfig()

# Ensure directories exist
config.DATA_DIR.mkdir(exist_ok=True)
config.STORAGE_DIR.mkdir(exist_ok=True)