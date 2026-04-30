"""
Module: adapters.file_storage_adapter
Purpose: Handles file system operations for market data files.
Dependencies: pathlib, typing
"""

from pathlib import Path
from typing import List, Set


class FileStorageAdapter:
    """
    Adapter for scanning and managing market data files in the data directory.
        
    INVARIANTS:
    - Only files starting with a ticker prefix and ending in .csv are considered.
    - Tickers are extracted by taking the string before the first underscore.
    
    USAGE:
        storage = FileStorageAdapter(Path("./data"))
        tickers = storage.get_available_tickers()
        path = storage.get_file_path_for_ticker("CRCL")
    """
    
    def __init__(self, data_dir: Path):
        """
        Initialize with dependency injection for the data directory path.
        
        Args:
            data_dir: Path object pointing to the directory containing CSV files.
        """
        self._data_dir = data_dir
        self._validate_directory()

    def get_available_tickers(self) -> List[str]:
        """
        Scans the data directory for CSV files and extracts unique tickers.
        
        Returns:
            Sorted list of unique tickers found in filenames.
        """
        tickers: Set[str] = set()
        
        # Pattern: TICKER_anything.csv
        for file_path in self._data_dir.glob("*.csv"):
            filename = file_path.name
            if "_" in filename:
                ticker = filename.split("_")[0].upper()
                tickers.add(ticker)
                
        return sorted(list(tickers))

    def get_file_path_for_ticker(self, ticker: str) -> Path:
        """
        Finds the full path for a given ticker's CSV file.
        
        Args:
            ticker: The symbol to look for (e.g., "CRCL").
            
        Returns:
            Path object to the first matching file.
            
        Raises:
            ValueError: If ticker is empty.
            FileNotFoundError: If no file matches the ticker.
        """
        if not ticker:
            raise ValueError("Ticker symbol cannot be empty")

        search_pattern = f"{ticker.upper()}_*.csv"
        for file_path in self._data_dir.glob(search_pattern):
            return file_path
            
        raise FileNotFoundError(f"No data file found for ticker: {ticker}")

    def _validate_directory(self) -> None:
        """
        Internal validation to ensure the data directory exists.
        
        Raises:
            NotADirectoryError: If the path is not a directory.
        """
        if not self._data_dir.exists():
            self._data_dir.mkdir(parents=True, exist_ok=True)
        
        if not self._data_dir.is_dir():
            raise NotADirectoryError(f"Path is not a directory: {self._data_dir}")