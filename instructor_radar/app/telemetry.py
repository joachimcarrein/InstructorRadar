"""Install count with a random install ID (opt-out with the add-on option `telemetry: false`).

Sent: a random install ID (stored in /data/install_id), the app slug and the app version. Nothing else: no planner,
no settings, no Home Assistant details, a neutral User-Agent. A failed ping never affects the app and is logged at
debug level only.
"""

from __future__ import annotations

import asyncio
import logging
import uuid
from pathlib import Path

import aiohttp

URL = "https://ha-app-installs.joachim-carrein.workers.dev/ping"
APP = "instructor_radar"
INTERVAL = 24 * 3600  # seconds
TIMEOUT = 5  # seconds
ID_FILE = "install_id"
log = logging.getLogger("instructor_radar.telemetry")


def install_id(data_dir: Path) -> str | None:
    """The stored random id, created on first use. None when it cannot be read or written."""
    path = data_dir / ID_FILE
    try:
        return str(uuid.UUID(path.read_text(encoding="utf-8").strip()))
    except (OSError, ValueError):
        pass
    new = str(uuid.uuid4())
    try:
        path.write_text(new, encoding="utf-8")
    except OSError:
        log.debug("Telemetry: cannot store the install id")
        return None
    return new


async def ping(payload: dict, url: str = URL) -> None:
    """One POST; every error is swallowed."""
    try:
        async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=TIMEOUT),
                                         headers={"User-Agent": "ha-app"}) as session:
            async with session.post(url, json=payload) as resp:
                log.debug("Telemetry ping: HTTP %s", resp.status)
    except Exception as exc:  # noqa: BLE001 - a failed ping must never matter
        log.debug("Telemetry ping failed: %s", type(exc).__name__)


async def _loop(data_dir: Path, version: str, url: str, interval: float) -> None:
    ident = install_id(data_dir)
    if ident is None:
        return
    payload = {"id": ident, "app": APP, "version": version}
    while True:
        await ping(payload, url)
        await asyncio.sleep(interval)


def start(enabled: bool, data_dir: Path, version: str, url: str = URL, interval: float = INTERVAL) -> asyncio.Task | None:
    """Ping now and every `interval` in the background; nothing at all (no id file either) when disabled."""
    if not enabled:
        return None
    return asyncio.create_task(_loop(data_dir, version, url, interval))
