import logging
import os
from datetime import datetime

# Ensure a logs directory exists
LOG_DIR = "logs"
if not os.path.exists(LOG_DIR):
    os.makedirs(LOG_DIR)

# Generate a filename based on the current date
log_filename = os.path.join(LOG_DIR, f"email_agent_{datetime.now().strftime('%Y-%m-%d')}.log")

def setup_logger():
    """
    Configures the global logging settings.
    """
    logger = logging.getLogger("EmailAutomationAgent")
    logger.setLevel(logging.INFO)

    # Prevent duplicate logs if the logger is initialized multiple times
    if logger.hasHandlers():
        return logger

    # 1. File Handler: Saves logs to a file
    file_handler = logging.FileHandler(log_filename)
    file_handler.setLevel(logging.INFO)

    # 2. Console Handler: Prints logs to the terminal
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)

    # Create a formatting style: Time - Level - Message
    formatter = logging.Formatter(
        '%(asctime)s | %(levelname)s | %(name)s | %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )

    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)

    # Add handlers to the logger
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return logger

# Instantiate the logger instance
agent_logger = setup_logger()