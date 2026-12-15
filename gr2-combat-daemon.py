#!/usr/bin/env python3
"""
GrimeAge2 Party Combat Daemon — Headless wrapper around AgentCoordinator.
Connects all chars, forms party, enables manual combat AI, manages reseeds.
Supervised by gr2-brain.py.
"""
import sys

sys.stdout.reconfigure(line_buffering=True)
import asyncio
import os
import signal
import time

# Portable import: try the daemon's own directory first, then canonical
# deployment paths (repo layout = same dir; live box = /home/hindsight).
_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
for _p in (_SCRIPT_DIR, '/home/hindsight', os.path.expanduser('~/.hermes/scripts')):
    if _p not in sys.path and os.path.isdir(_p):
        sys.path.insert(0, _p)
from grimeage_agent import AgentCoordinator

PID_FILE = os.path.expanduser('~/.hermes/gr2-combat-daemon.pid')
LOG_FILE = os.path.expanduser('~/.hermes/gr2-combat-daemon.log')


def log(msg):
    ts = time.strftime('%H:%M:%S')
    print(f'[{ts}] {msg}', flush=True)



def _write_pid_file(path, pid):
    """Synchronous PID-file write; call via asyncio.to_thread from async code."""
    with open(path, 'w') as f:
        f.write(str(pid))


def _open_log_file(path):
    """Synchronous append-open; call via asyncio.to_thread from async code.

    The handle is intentionally long-lived (assigned to sys.stdout for
    the daemon's lifetime); SIM115's context-manager suggestion does
    not apply — closing it would kill daemon logging.
    """
    fh = open(path, 'a')  # noqa: SIM115
    fh.reconfigure(line_buffering=True)  # flush every line — block buffering hides logs until 8KB
    return fh


async def main():
    coord = AgentCoordinator()

    def shutdown():
        coord._running = False
        log('🛑 Shutting down...')

    signal.signal(signal.SIGTERM, lambda *_a: shutdown())
    signal.signal(signal.SIGINT, lambda *_a: shutdown())

    await asyncio.to_thread(_write_pid_file, PID_FILE, os.getpid())

    try:
        # Redirect stdout to log file for daemon mode
        orig_stdout = sys.stdout
        try:
            log_fh = await asyncio.to_thread(_open_log_file, LOG_FILE)
            sys.stdout = log_fh
        except OSError:
            log_fh = None

        try:
            await coord.start()
            # Headless: ignore CLI input, just let the main loop run
            while coord._running:
                await asyncio.sleep(5)
        except KeyboardInterrupt:
            pass  # KeyboardInterrupt exits the loop below
        finally:
            if log_fh:
                log_fh.close()
                sys.stdout = orig_stdout
            await coord.stop()
    finally:
        if os.path.exists(PID_FILE):
            os.remove(PID_FILE)


if __name__ == '__main__':
    asyncio.run(main())
