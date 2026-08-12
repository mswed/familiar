import sys
from loguru import logger


def configure_logging():
    logger.remove()
    logger.add(sys.stderr, format="{time} | {level} | {extra[component]} | {message}")
