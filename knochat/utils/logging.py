import os
import logging
from logging.handlers import TimedRotatingFileHandler
from datetime import datetime
from configs.settings import settings

def setup_logging():
    log_dir = settings.LOGS_DIR
    os.makedirs(log_dir, exist_ok=True)
    
    # Runtime log file: logs/YYYY-MM-DD_app.log
    # We'll use TimedRotatingFileHandler but name it with date for clarity if needed.
    # Actually, TimedRotatingFileHandler handles rotation.
    # But the requirement says "logs/YYYY-MM-DD_app.log".
    # Let's just use a file handler that appends to a file named with today's date.
    
    today = datetime.now().strftime("%Y-%m-%d")
    log_file = log_dir / f"{today}_app.log"
    
    formatter = logging.Formatter(
        '[%(asctime)s] [%(levelname)s] [%(module)s] %(message)s'
    )
    
    # Root Logger
    logger = logging.getLogger()
    logger.setLevel(logging.DEBUG if settings.DEBUG else logging.INFO)
    
    # File Handler
    file_handler = logging.FileHandler(log_file)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    
    # Console Handler
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    logging.info("Logging initialized.")

# Initialize on import or call setup_logging() in server.py
