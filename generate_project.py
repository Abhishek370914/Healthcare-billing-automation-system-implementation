import os
from pathlib import Path

# Dictionary of all files and their content
files = {
    "src/utils/logger.py": '''from loguru import logger
import sys
from config.config import settings

def setup_logger():
    logger.remove()
    logger.add(sys.stdout, format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> - <level>{message}</level>", level=settings.log_level)
    logger.add(settings.log_file, format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function} - {message}", level=settings.log_level, rotation="10 MB", retention="30 days")
    return logger

log = setup_logger()
''',
    # Add more files here...
}

# Create all files
for filepath, content in files.items():
    file_path = Path(filepath)
    file_path.parent.mkdir(parents=True, exist_ok=True)
    file_path.write_text(content, encoding='utf-8')
    print(f"Created: {filepath}")

print("\nAll files created successfully!")