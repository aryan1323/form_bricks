import subprocess
import time
import sys
import os

STARTUP_WAIT_SECONDS = 15


def run_up():
    if not os.path.exists("docker-compose.yml"):
        sys.exit(1)

    try:
        subprocess.run(
            ["docker", "compose", "up", "-d"],
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
    except FileNotFoundError:
        sys.exit(1)
    except subprocess.CalledProcessError:
        sys.exit(1)

    time.sleep(STARTUP_WAIT_SECONDS)


def run_down():
    try:
        subprocess.run(
            ["docker", "compose", "down"],
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
    except FileNotFoundError:
        sys.exit(1)
    except subprocess.CalledProcessError:
        sys.exit(1)
