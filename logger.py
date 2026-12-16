
from loguru import logger
import os

os.makedirs(
    "logs",
    exist_ok=True
)

logger.add(
    "logs/automacao_{time:YYYY-MM-DD}.log",
    rotation="10 MB",
    retention="90 days",
    level="INFO",
    encoding="utf-8"
)

