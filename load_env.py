"""
Load environment variables from .env file.
Usage: from load_env import load_env; load_env()
"""
import os
from pathlib import Path


def load_env(env_path: str = None):
    """Load environment variables from a .env file."""
    path = Path(env_path or ".env")
    if not path.exists():
        return
    for line in path.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            key, _, value = line.partition("=")
            os.environ[key.strip()] = value.strip()