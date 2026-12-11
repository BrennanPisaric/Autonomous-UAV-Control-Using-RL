"""Console logging for the notebook: every line shows the time, the source and the level."""
import logging
import sys
from datetime import datetime


def setup(name: str, level: int = logging.INFO) -> logging.Logger:
    """Return a logger called `name` that prints `YYYY-MM-DD HH:MM:SS | name | LEVEL | message`."""
    logger = logging.getLogger(name)
    logger.setLevel(level)
    logger.handlers.clear()     # re-running a notebook cell must not print every line twice
    logger.propagate = False

    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(logging.Formatter('%(asctime)s | %(name)s | %(levelname)s | %(message)s',
                                           datefmt='%Y-%m-%d %H:%M:%S'))
    logger.addHandler(handler)

    logger.info('run started (started_at=%s)', datetime.now().astimezone().isoformat(timespec='seconds'))
    return logger
