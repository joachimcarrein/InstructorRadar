import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# The stdin reader is cancelled while stdin stays open (as under the Supervisor, `stdin: true`): asyncio.run() must
# still return, or the app hangs on stop until it is killed and Home Assistant shows it as failed.
SCRIPT = """
import asyncio
from app.__main__ import _stdin

async def main():
    task = asyncio.create_task(_stdin(None))
    await asyncio.sleep(0.3)
    task.cancel()

asyncio.run(main())
"""


def test_open_stdin_does_not_block_shutdown():
    # stdin is a pipe nobody writes to or closes (communicate() would close it, so it is not used here).
    proc = subprocess.Popen([sys.executable, "-c", SCRIPT], cwd=ROOT, stdin=subprocess.PIPE)  # noqa: S603 - fixed script
    try:
        assert proc.wait(timeout=10) == 0
    finally:
        proc.kill()
        proc.stdin.close()
