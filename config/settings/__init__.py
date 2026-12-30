"""Environment-aware settings selector.

Set DJANGO_ENV=production for production settings, otherwise development.
"""
import os

from dotenv import load_dotenv
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
load_dotenv(BASE_DIR / ".env")

env = os.getenv("DJANGO_ENV", "development").strip().lower()

if env == "production":
    from .production import *  # noqa: F401, F403
else:
    from .development import *  # noqa: F401, F403
