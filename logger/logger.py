import io
import logging
import sys
from functools import partial
from logging.handlers import RotatingFileHandler
from pathlib import Path

import yaml

try:
    import fcntl
except ImportError:
    fcntl = None


HISTORY_LEVEL = 39
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"
FORMAT = (
    "%(asctime)s %(levelname)-8s %(name)s "
    "[%(processName)s/%(threadName)s %(funcName)s:%(lineno)d] %(message)s"
)
HISTORY_FORMAT = "%(asctime)s %(name)s %(levelname)s %(message)s"

with Path(__file__).with_name("logger.yaml").open(encoding="utf-8") as file:
    settings = yaml.safe_load(file)

log_dir = Path(__file__).resolve().parents[1] / settings["DIRECTORY"]
history_file = log_dir / settings["HISTORY_FILE"]


class _ForkSafeRotatingFileHandler(RotatingFileHandler):
    def _open(self):
        # A child can inherit the stream during a write. Keep it unbuffered
        # so closing the inherited copy cannot flush a duplicate record.
        return io.TextIOWrapper(
            open(self.baseFilename, "ab", buffering=0),
            encoding=self.encoding, write_through=True,
        )

    def emit(self, record):
        try:
            # POSIX record locks belong to the process and are not inherited
            # by its children, even if they inherit the open descriptor.
            with open(self.baseFilename + ".lock", "ab") as lock:
                fcntl.lockf(lock, fcntl.LOCK_EX)
                # Reopen the current path for each write so a child's first
                # write after rollover goes to the active file.
                try:
                    if self.stream is not None:
                        self.stream.close()
                        self.stream = None
                    super().emit(record)
                finally:
                    if self.stream is not None:
                        self.stream.close()
                        self.stream = None
        except OSError:
            self.handleError(record)


def _file_handler(path, level, formatter):
    handler_type = _ForkSafeRotatingFileHandler if fcntl else RotatingFileHandler
    handler = handler_type(
        path, maxBytes=settings["FILE_SIZE"], backupCount=settings["FILE_COUNT"],
        encoding="utf-8", delay=True,
    )
    handler.setLevel(level)
    handler.setFormatter(formatter)
    return handler


def _configure_logger():
    log_dir.mkdir(parents=True, exist_ok=True)
    logging.addLevelName(HISTORY_LEVEL, "HISTORY")

    formatter = logging.Formatter(FORMAT, DATE_FORMAT)
    console = logging.StreamHandler(sys.stdout)
    console.setLevel(settings.get("CONSOLE_LEVEL", "INFO"))
    console.setFormatter(formatter)

    history = _file_handler(
        history_file, HISTORY_LEVEL, logging.Formatter(HISTORY_FORMAT, DATE_FORMAT),
    )
    history.addFilter(lambda record: record.levelno == HISTORY_LEVEL)

    handlers = [
        console,
        _file_handler(log_dir / settings["INFO_FILE"], logging.INFO, formatter),
        _file_handler(log_dir / settings["ERROR_FILE"], logging.ERROR, formatter),
        history,
    ]
    if settings["DEBUG_LOG"]:
        handlers.append(
            _file_handler(log_dir / settings["DEBUG_FILE"], logging.DEBUG, formatter)
        )

    logger = logging.getLogger(settings["LOGGER_NAME"])
    logger.propagate = False
    logger.setLevel(min(handler.level for handler in handlers))
    for handler in handlers:
        logger.addHandler(handler)
    return logger


LOGGER = _configure_logger()
LOGGER.history = partial(LOGGER.log, HISTORY_LEVEL)
LOGS = str(log_dir)
HISTORY = str(history_file)
HISTORY_FILES = (HISTORY,) + tuple(
    f"{HISTORY}.{index}" for index in range(1, settings["FILE_COUNT"] + 1)
)
