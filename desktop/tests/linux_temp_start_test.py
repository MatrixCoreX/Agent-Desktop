"""Check temporary-directory fallback in the same binary that ships in the .deb."""

import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time


def start(binary, sandbox, temporary, expected):
    log = sandbox / "startup.log"
    env = dict(os.environ, TMPDIR=str(temporary), XDG_CACHE_HOME=str(sandbox / "cache"),
               XDG_DATA_HOME=str(sandbox / "data"), XDG_CONFIG_HOME=str(sandbox / "config"),
               GDK_BACKEND="x11", LIBGL_ALWAYS_SOFTWARE="1")
    with log.open("w") as output:
        process = subprocess.Popen([binary], env=env, stdout=output, stderr=output)
        proc = Path("/proc") / str(process.pid)
        try:
            for _ in range(100):
                if process.poll() is not None:
                    break
                child_status = (proc / "task" / str(process.pid) / "children").read_text().split()
                names = set()
                for pid in child_status:
                    try:
                        names.add((Path("/proc") / pid / "comm").read_text().strip())
                    except FileNotFoundError:
                        continue
                if "WebKitWebProces" in names:
                    assert b"TMPDIR=" + os.fsencode(expected) in (proc / "environ").read_bytes().split(b"\0")
                    return
                time.sleep(.1)
            raise AssertionError(f"GTK window did not start: {log.read_text()}")
        finally:
            if process.poll() is None:
                process.terminate()
                process.wait(timeout=10)


if __name__ == "__main__":
    binary = Path(sys.argv[1]).resolve()
    with tempfile.TemporaryDirectory(prefix="desktop-temp-") as directory:
        sandbox = Path(directory)
        writable = sandbox / "caller-tmp"
        writable.mkdir()
        start(binary, sandbox, writable, writable)
        bad_path = sandbox / "not-a-directory"
        bad_path.touch()
        fallback = sandbox / "cache/org.agent-runtime.desktop/tmp"
        start(binary, sandbox, bad_path, fallback)
        assert fallback.stat().st_mode & 0o777 == 0o700
    print("LINUX_DESKTOP_TEMP_START ok")
