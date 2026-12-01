"""Private Pri-Fly registry and scratch space for native CLI tests (Linux/macOS)."""

import atexit
from contextlib import contextmanager
import errno
import fcntl
from functools import lru_cache
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tempfile
import threading


_setup_lock = threading.Lock()


def scratch_root(parent=None):
    """Return this process's private directory, including for parallel test cases."""
    root, _ = _leased_session(parent)
    return root


def _leased_session(parent=None):
    parent = Path(parent or tempfile.gettempdir()).resolve()
    with _setup_lock:
        return _session(parent)


def _remove_probe_link(marker):
    link = marker.readlink()
    target = marker.with_name(marker.name.removeprefix(".work-link-"))
    if link.is_symlink() and link.readlink() == target:
        link.unlink(missing_ok=True)
    marker.unlink()


@contextmanager
def probe_directory(prefix, work=None):
    """Expose a temporary fixture at an optional, previously unused --work path."""
    with tempfile.TemporaryDirectory(prefix=prefix, dir=scratch_root()) as directory:
        target = Path(directory)
        if work is None:
            yield target
            return
        link = work.absolute()
        link.parent.mkdir(parents=True, exist_ok=True)
        # Record the link before creating it so the next session can clean up after SIGKILL.
        marker = target.parent / (".work-link-" + target.name)
        marker.symlink_to(link)
        try:
            link.symlink_to(target, target_is_directory=True)
        except OSError:
            marker.unlink()
            raise
        try:
            yield target
        finally:
            _remove_probe_link(marker)


def _remove_session(root):
    # Keep the marker until all test data is gone. A second interruption during
    # cleanup must leave the remaining files discoverable by the next test.
    for marker in root.glob(".work-link-*"):
        if marker.is_symlink():
            _remove_probe_link(marker)
    for item in root.iterdir():
        if item.name == ".lease":
            continue
        if item.is_dir() and not item.is_symlink():
            shutil.rmtree(item)
        else:
            item.unlink()
    (root / ".lease").unlink()
    root.rmdir()


@lru_cache(maxsize=None)
def _session(parent):
    """Reclaim abandoned test sessions. A live session holds its lease until exit."""
    # Only this cleaner understands the probe's optional --work link.
    pool = parent / f"prifly-aif-tests-{os.getuid()}"
    pool.mkdir(mode=0o700, exist_ok=True)
    pool_fd = os.open(pool, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        info = os.fstat(pool_fd)
        if info.st_uid != os.getuid() or stat.S_IMODE(info.st_mode) != 0o700:
            raise PermissionError(f"Test directory must be private: {pool}")
        fcntl.flock(pool_fd, fcntl.LOCK_EX)
        for candidate in pool.glob("session-*"):
            if candidate.is_symlink() or not candidate.is_dir():
                continue
            try:
                lease = os.open(candidate / ".lease", os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
            except OSError as error:
                if error.errno in (errno.ENOENT, errno.ENOTDIR, errno.ELOOP):
                    continue
                raise
            try:
                if not stat.S_ISREG(os.fstat(lease).st_mode):
                    continue
                try:
                    fcntl.flock(lease, fcntl.LOCK_EX | fcntl.LOCK_NB)
                except BlockingIOError:
                    continue
                _remove_session(candidate)
            finally:
                os.close(lease)
        root = Path(tempfile.mkdtemp(prefix="session-", dir=pool))
        lease = os.open(root / ".lease", os.O_CREAT | os.O_EXCL | os.O_RDONLY, 0o600)
        fcntl.flock(lease, fcntl.LOCK_EX)
    finally:
        os.close(pool_fd)

    owner_pid = os.getpid()

    def cleanup():
        if os.getpid() == owner_pid:
            try:
                _remove_session(root)
            finally:
                os.close(lease)

    atexit.register(cleanup)
    return root, lease


def monitor_directories(home):
    # Older releases use Go's os.UserConfigDir. Current releases use HOME directly.
    config = home / ("Library/Application Support" if sys.platform == "darwin" else ".config")
    return home / ".prifly/monitor", config / "Pri-Fly/monitor"


def cli_environment(home=None):
    """Set HOME for the test CLI. Git, compilers and live hosts keep their own environment."""
    if home is None:
        home = scratch_root() / "home"
    home = Path(home).resolve()
    # Released CLIs register on init and open this log before spawning on :7777.
    # Reserve the log name in the private home. Explicit test monitors use their
    # own port and stdout, and the real registration protocol stays testable.
    for directory in monitor_directories(home):
        (directory / "server.log").mkdir(parents=True, exist_ok=True)
    return {**os.environ, "HOME": str(home), "XDG_CONFIG_HOME": str(home / ".config")}


def run_fixture(command):
    """Run an ad hoc acceptance script in an owned work directory."""
    if not command:
        raise SystemExit("Usage: fixture_environment.py COMMAND [ARG ...]")
    root, lease = _leased_session()
    work = root / "work"
    temporary = root / "tmp"
    work.mkdir()
    temporary.mkdir()
    if os.path.dirname(command[0]):
        command = [os.path.abspath(command[0]), *command[1:]]
    env = {**cli_environment(), "TMPDIR": str(temporary)}
    # If the launcher is killed, a still-running script retains the directory lock.
    status = subprocess.run(command, cwd=work, env=env, pass_fds=(lease,)).returncode
    return 128 - status if status < 0 else status


if __name__ == "__main__":
    raise SystemExit(run_fixture(sys.argv[1:]))
