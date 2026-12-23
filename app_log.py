"""Log files: one per day in the Logs folder, keeping only the last 10.

The files are called GeneticAlgo_YYYYMMDD.log. Each module writes with its own
logger, logging.getLogger('GeneticAlgo.<module>'). The level can be changed
with the environment variable GENETICALGO_LOG_LEVEL (DEBUG, INFO, WARNING...).
"""
import logging
import os
import sys
from datetime import date, datetime
from pathlib import Path

LOGGER_NAME = 'GeneticAlgo'
FORMAT = '%(asctime)s %(levelname)-8s %(name)s: %(message)s'
FILE_PREFIX = 'GeneticAlgo_'
DATE_FORMAT = '%Y%m%d'
KEEP_FILES = 10


def default_log_folder():
    # The packaged Mac app cannot write next to itself: use the standard place
    if getattr(sys, 'frozen', False):
        return Path.home() / 'Library' / 'Logs' / 'AlgoritmosGeneticos'
    return Path(__file__).resolve().parent / 'Logs'


def log_file(folder, day):
    return Path(folder) / f'{FILE_PREFIX}{day.strftime(DATE_FORMAT)}.log'


def remove_old_logs(folder):
    """Keep the KEEP_FILES most recent logs. Other files are not touched."""
    logs = []
    for path in Path(folder).glob(f'{FILE_PREFIX}*.log'):
        try:
            day = datetime.strptime(path.stem[len(FILE_PREFIX):], DATE_FORMAT)
        except ValueError:
            continue  # Not one of our daily logs
        logs.append((day, path))

    for _, path in sorted(logs)[:-KEEP_FILES]:
        try:
            path.unlink()
        except OSError:
            pass  # It will be tried again next time


class DailyFileHandler(logging.FileHandler):
    """Writes to the file of the day, even if the app is open at midnight."""

    def __init__(self, folder):
        self.folder = Path(folder)
        self.folder.mkdir(parents=True, exist_ok=True)
        self.day = date.today()
        super().__init__(log_file(self.folder, self.day), encoding='utf-8')
        remove_old_logs(self.folder)

    def emit(self, record):
        day = date.fromtimestamp(record.created)
        new_day = day != self.day
        if new_day:
            self.day = day
            if self.stream:
                self.stream.close()
                self.stream = None  # The parent opens the new file
            self.baseFilename = os.path.abspath(log_file(self.folder, day))
        super().emit(record)
        if new_day:
            remove_old_logs(self.folder)


def setup_logging(folder=None):
    """Call once, when the program starts."""
    logger = logging.getLogger(LOGGER_NAME)
    if logger.handlers:
        return
    folder = folder or default_log_folder()
    try:
        level = os.environ.get('GENETICALGO_LOG_LEVEL', 'INFO')
        logger.setLevel(level.upper())
    except ValueError:
        logger.setLevel(logging.INFO)
    try:
        handler = DailyFileHandler(folder)
    except OSError as error:
        # The program works the same without a log file
        logger.warning('No se puede escribir el log en %s: %s', folder, error)
        return
    handler.setFormatter(logging.Formatter(FORMAT))
    logger.addHandler(handler)
