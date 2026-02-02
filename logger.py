import logging
import getpass
import os
import config

class UserFilter(logging.Filter):
    """Injects the current user into log records."""
    def filter(self, record):
        record.user = getpass.getuser()
        return True

def setup_logger(name="cui_scanner"):
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)

    # Prevent adding handlers multiple times
    if logger.hasHandlers():
        return logger

    # File Handler (Audit Log)
    file_handler = logging.FileHandler(config.LOG_FILE)
    file_handler.setLevel(logging.INFO)
    file_formatter = logging.Formatter(config.LOG_FORMAT, datefmt=config.DATE_FORMAT)
    file_handler.setFormatter(file_formatter)
    file_handler.addFilter(UserFilter())

    # Console Handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_formatter = logging.Formatter(config.LOG_FORMAT, datefmt=config.DATE_FORMAT)
    console_handler.setFormatter(console_formatter)
    console_handler.addFilter(UserFilter())

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return logger
