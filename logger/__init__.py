from .logger import PreconfiguredLogger

# instantiate logger
LOGGER = PreconfiguredLogger.instance
"""preconfigured Singleton logger instance, for settings refer 'logger.yaml'"""

HISTORY = PreconfiguredLogger.HIS_LOG
HISTORY_FILES = (HISTORY,) + tuple(
    f"{HISTORY}.{index}" for index in range(1, PreconfiguredLogger.BACK_COUNT + 1)
)
LOGS = PreconfiguredLogger.log_folder
