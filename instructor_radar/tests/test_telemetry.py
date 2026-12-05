"""Install count with a random install ID: nothing when switched off, never an error when the ping fails."""

import asyncio
import logging
import re
import uuid

from aiohttp import web

from app import telemetry
from app.config import parse_options

RAW = {"base_url": "https://planner.example", "username": "u", "password": "p"}


def test_option_defaults_on_and_can_be_switched_off():
    assert parse_options(RAW).telemetry is True
    assert parse_options({**RAW, "telemetry": False}).telemetry is False


def test_app_slug_is_valid():
    assert re.fullmatch(r"[a-z0-9_-]{1,40}", telemetry.APP)


async def test_off_sends_nothing_and_creates_no_id(tmp_path, monkeypatch):
    async def fail(*_args, **_kwargs):
        raise AssertionError("ping sent while telemetry is off")

    monkeypatch.setattr(telemetry, "ping", fail)
    assert telemetry.start(False, tmp_path, "1.0") is None
    await asyncio.sleep(0)
    assert list(tmp_path.iterdir()) == []


async def test_sends_only_id_app_and_version_and_reuses_id(aiohttp_server, tmp_path):
    received = []

    async def handle(request):
        received.append(await request.json())
        return web.Response(status=204)

    app = web.Application()
    app.router.add_post("/ping", handle)
    server = await aiohttp_server(app)
    for start in (1, 2):  # two starts of the app
        task = telemetry.start(True, tmp_path, "2026.12.1", url=str(server.make_url("/ping")))
        async with asyncio.timeout(5):
            while len(received) < start:
                await asyncio.sleep(0.01)
        task.cancel()
    assert received[0] == received[1]
    assert set(received[0]) == {"id", "app", "version"}
    assert received[0]["app"] == "instructor_radar" and received[0]["version"] == "2026.12.1"
    uuid.UUID(received[0]["id"])


async def test_failure_is_silent(aiohttp_server, tmp_path, caplog):
    caplog.set_level(logging.DEBUG)

    async def broken(_request):
        raise web.HTTPInternalServerError()

    app = web.Application()
    app.router.add_post("/ping", broken)
    server = await aiohttp_server(app)
    await telemetry.ping({"id": "x"}, str(server.make_url("/ping")))  # HTTP 500
    await telemetry.ping({"id": "x"}, "http://127.0.0.1:1/ping")  # unreachable
    await telemetry.ping({"id": "x"}, "not a url")  # broken
    assert not [r for r in caplog.records if r.name.startswith("instructor_radar") and r.levelno > logging.DEBUG]
