# awpcopilot/core/ingest/utils.py
import os
import re
import logging

# global flag to enable or disable logging
LOGGING_SETTING = True

# ensure a directory exists, create it if missing
def ensure_dir(path: str):
    os.makedirs(path, exist_ok=True)

# generate the next sequential filename with given prefix and extension
def get_next_filename(directory: str, prefix: str, extension: str) -> str:
    existing = [
        fname
        for fname in os.listdir(directory)
        if fname.startswith(prefix) and fname.endswith(extension)
    ]
    nums = []
    pattern = re.compile(rf'^{re.escape(prefix)}(\d{{4}}){re.escape(extension)}$')
    for fname in existing:
        m = pattern.match(fname)
        if m:
            nums.append(int(m.group(1)))
    next_num = max(nums) + 1 if nums else 1
    return f"{prefix}{next_num:04d}{extension}"

# configure logging with a simple timestamped format
def setup_logging(level=logging.INFO):
    logging.basicConfig(
        format="%(asctime)s | %(levelname)s | %(message)s",
        level=level
    )
          
# log a message if logging is enabled
def log_info(message: str):
    if LOGGING_SETTING:
        logging.info(message)