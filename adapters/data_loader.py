"""
Module: adapters.data_loader
Purpose: Load and transform historical IPO market data from CSV to domain models.
Dependencies: pandas, numpy, domain.models
"""

import pandas as pd
import numpy as np
from pathlib import Path
from domain.models import MarketData


class CsvDataLoader:
    """
    Handles loading of CSV files and conversion into optimized MarketData objects.
    
    INVARIANTS:
    - Data is always sorted by timestamp ascending to ensure simulation integrity.
    - All resulting arrays maintain 1:1 index mapping.
    
    USAGE:
        loader = CsvDataLoader(Path("data/CRCL_data.csv"))
        market_data = loader.load("CRCL")
    """

    def __init__(self, data_file_path: Path):
        """
        Initialize with the specific file path to load.
        
        Args:
            data_file_path: Validated path to the CSV file.
            
        Raises:
            FileNotFoundError: If the provided path does not exist.
        """
        if not data_file_path.exists():
            raise FileNotFoundError(f"Data file not found at: {data_file_path}")
        self._file_path = data_file_path

    def load(self, ticker: str) -> MarketData:
        """
        Reads CSV, performs type conversion, and returns a MarketData DTO.
        
        Args:
            ticker: The symbol associated with the data (e.g., "CRCL").
            
        Returns:
            MarketData instance with vectorized numpy arrays for fast access.
            
        Raises:
            ValueError: If required columns are missing in the CSV.
        """
        # Load only necessary columns to save memory
        df = pd.read_csv(self._file_path)
        self._validate_columns(df)
        
        # Ensure chronological order
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df = df.sort_values('timestamp').reset_index(drop=True)
        
        return MarketData(
            ticker=ticker,
            timestamps=df['timestamp'].values,
            opens=df['open'].values.astype(np.float64),
            highs=df['high'].values.astype(np.float64),
            lows=df['low'].values.astype(np.float64),
            closes=df['close'].values.astype(np.float64),
            volumes=df['volume'].values.astype(np.float64)
        )

    def _validate_columns(self, df: pd.DataFrame) -> None:
        """
        Checks for required OHLCV columns in the dataframe.
        
        Raises:
            ValueError: If any mandatory column is missing.
        """
        required = {'timestamp', 'open', 'high', 'low', 'close', 'volume'}
        missing = required - set(df.columns)
        if missing:
            raise ValueError(f"CSV is missing required columns: {missing}")