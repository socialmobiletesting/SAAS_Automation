"""Screenshot capture helper — xdist-safe naming, used by pages and conftest alike."""

import os
from datetime import datetime

from config import settings

try:
    import xdist  # noqa: F401
    _HAS_XDIST = True
except ImportError:
    _HAS_XDIST = False


def _worker_tag() -> str:
    worker_id = os.getenv("PYTEST_XDIST_WORKER", "")
    return f"{worker_id}_" if worker_id else ""


def capture(page, name: str) -> str:
    """Take a full-page screenshot and return its path. Safe to call from any
    xdist worker — filenames are namespaced with worker id + timestamp."""
    os.makedirs(settings.screenshot_dir, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    filename = f"{_worker_tag()}{name}_{timestamp}.png"
    filepath = os.path.join(settings.screenshot_dir, filename)
    page.screenshot(path=filepath, full_page=True)
    return filepath
