import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path


def setup_logging(level: int = logging.INFO) -> None:
    """Set up logging for the GitPulse application.
    
    Logs INFO level and above to the console.
    Logs DEBUG level and above to logs/gitpulse.log with a detailed format.
    """
    # Create logs directory if it doesn't exist
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    log_file = log_dir / "gitpulse.log"

    # Root logger configuration
    root_logger = logging.getLogger("gitpulse")
    root_logger.setLevel(logging.DEBUG)  # Capture everything, handlers will filter

    # Prevent duplicate handlers if setup_logging is called multiple times
    if root_logger.handlers:
        return

    # Console handler (INFO and above)
    console_handler = logging.StreamHandler()
    console_handler.setLevel(level)
    console_format = logging.Formatter(
        "[%(levelname)s] %(message)s"
    )
    console_handler.setFormatter(console_format)
    root_logger.addHandler(console_handler)

    # File handler (DEBUG and above, rotating to prevent disk fill-up)
    file_handler = RotatingFileHandler(
        log_file, maxBytes=5 * 1024 * 1024, backupCount=3, encoding="utf-8"
    )
    file_handler.setLevel(logging.DEBUG)
    file_format = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )
    file_handler.setFormatter(file_format)
    root_logger.addHandler(file_handler)

    logger = logging.getLogger("gitpulse.logger")
    logger.debug("Logging initialized successfully.")
