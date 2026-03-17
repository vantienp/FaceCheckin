import logging
import sys
import os
from pathlib import Path

# Base directory: internal-checkin/
BASE_DIR = Path(__file__).resolve().parent.parent.parent

# Log configuration
LOG_DIR = BASE_DIR / "data" / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)
LOG_FILE = LOG_DIR / "app.log"

# Standard log format
# Example: 2026-03-09 12:00:00,000 - name - INFO - Message
LOG_FORMAT = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

def get_logger(name: str, level: int = logging.INFO, console_level: int = logging.WARNING) -> logging.Logger:
    """
    Get a configured logger with console and file handlers.
    :param name: Logger name
    :param level: Base log level for the logger
    :param console_level: Log level for the console output (default: WARNING to keep terminal clean)
    """
    logger = logging.getLogger(name)
    
    # Avoid duplicate handlers if logger is already configured
    if logger.hasHandlers():
        return logger
        
    logger.setLevel(level)
    
    formatter = logging.Formatter(LOG_FORMAT, datefmt=DATE_FORMAT)
    
    # Console Handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    console_handler.setLevel(console_level)
    logger.addHandler(console_handler)
    
    # File Handler
    try:
        file_handler = logging.FileHandler(LOG_FILE, encoding='utf-8')
        file_handler.setFormatter(formatter)
        file_handler.setLevel(level) # File usually keeps the base level (e.g., INFO)
        logger.addHandler(file_handler)
    except Exception as e:
        print(f"Warning: Could not setup file logging: {e}")
        
    return logger

# Create a default logger for the app
logger = get_logger("InternalCheckin")
