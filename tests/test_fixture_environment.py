"""Check the operator registry during project init and cleanup on probe failure."""

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile


def main(binary):
    tests = Path(__file__).resolve().parent
    with tempfile.TemporaryDirectory(prefix="aif-env-") as temporary:
        root = Path(temporary)
        operator = root / "operator"
        registry = operator / ".prifly/monitor/sources"
        registry.mkdir(parents=True)
        (registry / ".operator").write_text("keep")
        env = {**os.environ, "HOME": str(operator), "XDG_CONFIG_HOME": str(operator / ".config"),
               "TMPDIR": str(root)}
        # Keep the fixture open while checking both registries. A cleanup-only fix
        # could otherwise pass even though the operator had already seen the Run.
        code = """
import json, sys
from pathlib import Path
import verify
from unified_measurement import owned_fixture
try:
    with owned_fixture("aif-failed-") as folder:
        _, authority = verify.prepare_repository(Path(sys.argv[1]), folder)
        print(json.dumps([str(folder), verify.cli_environment()["HOME"]]), flush=True)
        input()
        raise KeyboardInterrupt
except KeyboardInterrupt:
    assert not folder.exists()
"""
        with subprocess.Popen([sys.executable, "-B", "-c", code, str(binary)], cwd=tests / "probes",
                              env={**env, "PYTHONPATH": str(tests)}, stdin=subprocess.PIPE,
                              stdout=subprocess.PIPE, text=True) as process:
            try:
                fixture, home = map(Path, json.loads(process.stdout.readline()))
                entries = (home / ".prifly/monitor/sources").iterdir()
                assert {p.read_text() for p in entries} == {str((fixture / "authority").resolve())}
                assert {p.name: p.read_text() for p in registry.iterdir()} == {".operator": "keep"}
            finally:
                process.communicate("\n", timeout=30)
            assert process.returncode == 0
            assert not fixture.exists() and not home.exists()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", required=True, type=Path)
    main(parser.parse_args().binary.resolve(strict=True))
